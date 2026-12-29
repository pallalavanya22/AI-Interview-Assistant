from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from models import db
from models.student_profile import StudentProfile
from models.education import Education
from models.user import User
from datetime import datetime

profile_bp = Blueprint('profile', __name__)

QUALIFICATION_TYPES = [
    "10th / SSC",
    "Intermediate / 12th",
    "Diploma",
    "Undergraduate (B.Tech / B.E. / B.Sc. / B.Com. / BCA / BA)",
    "Postgraduate (M.Tech / MBA / MCA / M.Sc. / MA)",
    "Other"
]

# Authentication decorator
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

@profile_bp.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session.get('user_id'))
    if not user:
        session.clear()
        flash('User account not found. Please log in again.', 'error')
        return redirect(url_for('auth.login'))

    profile = StudentProfile.query.filter_by(user_id=user.id).first()
    educations = Education.query.filter_by(user_id=user.id).order_by(
        Education.start_year.asc(), Education.passing_year.asc()
    ).all()

    from models.interview import Interview, InterviewQuestion
    from models.improvement_plan import ImprovementPlan
    from models.skill_gap import SkillGapAnalysis
    import pandas as pd
    import json

    completed_interviews = Interview.query.filter_by(user_id=user.id, status='completed').all()
    latest_plan = ImprovementPlan.query.filter_by(user_id=user.id).order_by(ImprovementPlan.created_at.desc()).first()

    # DATA ANALYSIS & KPIs USING PANDAS
    total_interviews = len(completed_interviews)
    average_score = 0
    readiness = 0
    avg_correctness = 0.0
    avg_relevance = 0.0
    avg_match_percentage = 0.0
    most_frequent_weakness = "N/A"

    # 1. Interview Question Analytics
    questions = InterviewQuestion.query.join(Interview).filter(Interview.user_id == user.id, InterviewQuestion.user_answer != None).all()
    if questions:
        q_data = [{
            'correctness': q.correctness_score or 0,
            'relevance': q.relevance_score or 0,
            'overall': q.overall_score or 0
        } for q in questions]

        df_q = pd.DataFrame(q_data)
        avg_correctness = round(df_q['correctness'].mean(), 1)
        avg_relevance = round(df_q['relevance'].mean(), 1)

    # 2. Improvement Plan Analytics (Weakness counting)
    all_plans = ImprovementPlan.query.filter_by(user_id=user.id).all()
    if all_plans:
        total_score = sum(plan.overall_score for plan in all_plans)
        average_score = round((total_score / len(all_plans)) * 10)

        weaknesses_list = []
        for p in all_plans:
            weaknesses_list.extend(p.get_weak_skills())

        if weaknesses_list:
            df_w = pd.DataFrame({'weakness': weaknesses_list})
            most_frequent_weakness = df_w['weakness'].mode()[0] if not df_w.empty else "N/A"

    # 3. Skill Gap Match Percentage Analytics
    skill_gaps = SkillGapAnalysis.query.filter_by(user_id=user.id).all()
    if skill_gaps:
        match_percentages = []
        for sg in skill_gaps:
            matching = len(sg.get_matching_skills())
            missing = len(sg.get_missing_skills())
            total = matching + missing
            if total > 0:
                match_percentages.append((matching / total) * 100)
        if match_percentages:
            df_sg = pd.DataFrame({'match_pct': match_percentages})
            avg_match_percentage = round(df_sg['match_pct'].mean(), 1)

    readiness = average_score
    if latest_plan:
        readiness = round(((latest_plan.overall_score * 10) + average_score) / 2)

    stats = {
        'total_interviews': total_interviews,
        'average_score': average_score,
        'readiness': readiness,
        'avg_correctness': avg_correctness,
        'avg_relevance': avg_relevance,
        'most_frequent_weakness': most_frequent_weakness,
        'avg_match_percentage': avg_match_percentage
    }

    return render_template(
        'dashboard.html',
        user=user,
        profile=profile,
        educations=educations,
        stats=stats,
        latest_plan=latest_plan
    )


def _parse_int(val):
    if not val:
        return None
    try:
        return int(str(val).strip())
    except (ValueError, TypeError):
        return None

def _parse_float(val):
    if not val:
        return None
    try:
        return round(float(str(val).strip()), 2)
    except (ValueError, TypeError):
        return None

def _calc_percentage(obtained, max_m, manual_pct):
    if obtained is not None and max_m is not None and max_m > 0:
        if obtained > max_m:
            raise ValueError(f"Marks obtained ({obtained}) cannot exceed maximum marks ({max_m}).")
        return round((obtained / max_m) * 100, 2)
    elif manual_pct is not None:
        if manual_pct < 0 or manual_pct > 100:
            raise ValueError("Percentage must be between 0.00% and 100.00%.")
        return round(manual_pct, 2)
    return None

@profile_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    user_id = session['user_id']
    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    educations = Education.query.filter_by(user_id=user_id).order_by(
        Education.start_year.asc(), Education.passing_year.asc()
    ).all()

    if request.method == 'POST':
        if not profile:
            profile = StudentProfile(user_id=user_id)
            db.session.add(profile)

        # 1. Preserve existing core fields
        college = (request.form.get('college') or '').strip()
        degree = (request.form.get('degree') or '').strip()
        grad_year_str = request.form.get('graduation_year')

        if college:
            profile.college = college
        if degree:
            profile.degree = degree
        profile.graduation_year = _parse_int(grad_year_str)

        profile.target_role = request.form.get('target_role')
        profile.experience_level = request.form.get('experience_level')
        profile.skills = request.form.get('skills')
        profile.target_companies = request.form.get('target_companies')

        try:
            # 2. Save / Update Undergraduate (B.Tech / B.E. / Other)
            ug_edu = Education.query.filter(
                Education.user_id == user_id,
                (Education.qualification_type.ilike('%Undergraduate%') | Education.qualification_type.ilike('%B.Tech%'))
            ).first()

            if college or degree:
                if not ug_edu:
                    ug_edu = Education(user_id=user_id, qualification_type='Undergraduate (B.Tech / B.E. / Other)')
                    db.session.add(ug_edu)
                ug_edu.institution_name = college or 'Not specified'
                ug_edu.stream_specialization = degree
                ug_edu.passing_year = profile.graduation_year
                ug_edu.start_year = _parse_int(request.form.get('ug_start_year'))
                ug_edu.current_status = request.form.get('ug_current_status') or ('Pursuing' if profile.experience_level == 'Student' else 'Completed')

                # B.Tech uses percentage directly and/or CGPA (Marks Obtained and Max Marks removed from B.Tech form)
                ug_pct = _parse_float(request.form.get('ug_percentage'))
                if ug_pct is not None:
                    if ug_pct < 0 or ug_pct > 100:
                        raise ValueError("B.Tech percentage must be between 0.00% and 100.00%.")
                    ug_edu.percentage = round(ug_pct, 2)
                elif not request.form.get('ug_percentage'):
                    ug_edu.percentage = None

                ug_cgpa = _parse_float(request.form.get('ug_cgpa'))
                if ug_cgpa is not None:
                    if ug_cgpa < 0 or ug_cgpa > 10.0:
                        raise ValueError("B.Tech CGPA must be between 0.0 and 10.0.")
                    ug_edu.cgpa = round(ug_cgpa, 2)
                elif not request.form.get('ug_cgpa'):
                    ug_edu.cgpa = None

            # 3. Save / Update Intermediate / 12th
            inter_college = (request.form.get('inter_college') or '').strip()
            inter_board = (request.form.get('inter_board') or '').strip()
            inter_stream = (request.form.get('inter_stream') or '').strip()
            inter_edu = Education.query.filter(
                Education.user_id == user_id,
                (Education.qualification_type.ilike('%Intermediate%') | Education.qualification_type.ilike('%12th%'))
            ).first()

            if inter_college or inter_board or inter_stream or request.form.get('inter_passing_year'):
                if not inter_edu:
                    inter_edu = Education(user_id=user_id, qualification_type='Intermediate / 12th')
                    db.session.add(inter_edu)
                inter_edu.institution_name = inter_college or 'Junior College / Higher Secondary'
                inter_edu.board_university = inter_board
                inter_edu.stream_specialization = inter_stream
                inter_edu.start_year = _parse_int(request.form.get('inter_start_year'))
                inter_edu.passing_year = _parse_int(request.form.get('inter_passing_year'))

                inter_obtained = _parse_float(request.form.get('inter_marks_obtained'))
                inter_max = _parse_float(request.form.get('inter_max_marks'))
                inter_pct = _parse_float(request.form.get('inter_percentage'))
                inter_edu.marks_obtained = inter_obtained
                inter_edu.max_marks = inter_max
                inter_edu.percentage = _calc_percentage(inter_obtained, inter_max, inter_pct)
                inter_edu.current_status = 'Completed'

            # 4. Save / Update Diploma (Optional)
            diploma_college = (request.form.get('diploma_college') or '').strip()
            diploma_board = (request.form.get('diploma_board') or '').strip()
            diploma_spec = (request.form.get('diploma_specialization') or '').strip()
            diploma_edu = Education.query.filter(
                Education.user_id == user_id,
                Education.qualification_type.ilike('%Diploma%')
            ).first()

            if diploma_college or diploma_board or diploma_spec or request.form.get('diploma_passing_year'):
                if not diploma_edu:
                    diploma_edu = Education(user_id=user_id, qualification_type='Diploma')
                    db.session.add(diploma_edu)
                diploma_edu.institution_name = diploma_college or 'Polytechnic / Diploma College'
                diploma_edu.board_university = diploma_board
                diploma_edu.stream_specialization = diploma_spec
                diploma_edu.start_year = _parse_int(request.form.get('diploma_start_year'))
                diploma_edu.passing_year = _parse_int(request.form.get('diploma_passing_year'))

                dip_obtained = _parse_float(request.form.get('diploma_marks_obtained'))
                dip_max = _parse_float(request.form.get('diploma_max_marks'))
                dip_pct = _parse_float(request.form.get('diploma_percentage'))
                diploma_edu.marks_obtained = dip_obtained
                diploma_edu.max_marks = dip_max
                diploma_edu.percentage = _calc_percentage(dip_obtained, dip_max, dip_pct)
                diploma_edu.current_status = 'Completed'

            # 5. Save / Update 10th / SSC
            ssc_school = (request.form.get('ssc_school') or '').strip()
            ssc_board = (request.form.get('ssc_board') or '').strip()
            ssc_edu = Education.query.filter(
                Education.user_id == user_id,
                (Education.qualification_type.ilike('%10th%') | Education.qualification_type.ilike('%SSC%'))
            ).first()

            if ssc_school or ssc_board or request.form.get('ssc_passing_year'):
                if not ssc_edu:
                    ssc_edu = Education(user_id=user_id, qualification_type='10th / SSC')
                    db.session.add(ssc_edu)
                ssc_edu.institution_name = ssc_school or 'High School'
                ssc_edu.board_university = ssc_board
                ssc_edu.stream_specialization = 'General'
                ssc_edu.start_year = _parse_int(request.form.get('ssc_start_year'))
                ssc_edu.passing_year = _parse_int(request.form.get('ssc_passing_year'))

                ssc_obtained = _parse_float(request.form.get('ssc_marks_obtained'))
                ssc_max = _parse_float(request.form.get('ssc_max_marks'))
                ssc_pct = _parse_float(request.form.get('ssc_percentage'))
                ssc_edu.marks_obtained = ssc_obtained
                ssc_edu.max_marks = ssc_max
                ssc_edu.percentage = _calc_percentage(ssc_obtained, ssc_max, ssc_pct)
                ssc_edu.current_status = 'Completed'

            db.session.commit()
            flash('Profile and Educational Qualifications updated successfully!', 'success')
            return redirect(url_for('profile.edit_profile'))

        except ValueError as ve:
            flash(str(ve), 'error')
            return redirect(url_for('profile.edit_profile'))
        except Exception as e:
            db.session.rollback()
            flash(f'An error occurred while saving profile: {str(e)}', 'error')
            return redirect(url_for('profile.edit_profile'))

    # Build edu_by_type dictionary for clean rendering
    edu_by_type = {
        'ug': next((e for e in educations if 'Undergraduate' in e.qualification_type or 'B.Tech' in e.qualification_type or 'B.E' in e.qualification_type), None),
        'inter': next((e for e in educations if 'Intermediate' in e.qualification_type or '12th' in e.qualification_type), None),
        'diploma': next((e for e in educations if 'Diploma' in e.qualification_type), None),
        'ssc': next((e for e in educations if '10th' in e.qualification_type or 'SSC' in e.qualification_type), None),
    }

    return render_template(
        'profile.html',
        profile=profile,
        educations=educations,
        edu_by_type=edu_by_type,
        qualification_types=QUALIFICATION_TYPES
    )


# --------------------------------------------------------------------------
# EDUCATION DETAILS API & CRUD ROUTES
# --------------------------------------------------------------------------

def _parse_education_data(req):
    """Extracts and validates education fields from form or json."""
    data = req.get_json() if req.is_json else req.form

    qual_type = data.get('qualification_type', '').strip()
    institution = data.get('institution_name', '').strip()
    board = data.get('board_university', '').strip()
    stream = data.get('stream_specialization', '').strip()
    status = data.get('current_status', 'Completed').strip()

    start_year = None
    if data.get('start_year'):
        try:
            start_year = int(data.get('start_year'))
        except (ValueError, TypeError):
            pass

    passing_year = None
    if data.get('passing_year'):
        try:
            passing_year = int(data.get('passing_year'))
        except (ValueError, TypeError):
            pass

    marks_obtained = None
    if data.get('marks_obtained'):
        try:
            marks_obtained = float(data.get('marks_obtained'))
        except (ValueError, TypeError):
            pass

    max_marks = None
    if data.get('max_marks'):
        try:
            max_marks = float(data.get('max_marks'))
        except (ValueError, TypeError):
            pass

    # Percentage calculation: auto-calculate if marks provided, else check manual entry
    percentage = None
    if marks_obtained is not None and max_marks is not None and max_marks > 0:
        if marks_obtained > max_marks:
            raise ValueError(f"Marks obtained ({marks_obtained}) cannot exceed maximum marks ({max_marks}).")
        percentage = round((marks_obtained / max_marks) * 100, 2)
    elif data.get('percentage'):
        try:
            percentage = round(float(data.get('percentage')), 2)
            if percentage < 0 or percentage > 100:
                raise ValueError("Percentage must be between 0.00% and 100.00%.")
        except ValueError:
            raise

    cgpa = None
    if data.get('cgpa'):
        try:
            cgpa = round(float(data.get('cgpa')), 2)
            if cgpa < 0 or cgpa > 10.0:
                raise ValueError("CGPA must be between 0.0 and 10.0.")
        except ValueError:
            raise

    if start_year and passing_year and passing_year < start_year:
        raise ValueError("Passing / Expected year cannot be earlier than start year.")

    return {
        'qualification_type': qual_type,
        'institution_name': institution,
        'board_university': board,
        'stream_specialization': stream,
        'start_year': start_year,
        'passing_year': passing_year,
        'marks_obtained': marks_obtained,
        'max_marks': max_marks,
        'percentage': percentage,
        'cgpa': cgpa,
        'current_status': status or 'Completed'
    }


@profile_bp.route('/profile/education/add', methods=['POST'])
@login_required
def add_education():
    user_id = session['user_id']
    is_ajax = request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    try:
        data = _parse_education_data(request)
        if not data['qualification_type'] or not data['institution_name']:
            err_msg = "Qualification Type and Institution / School Name are required."
            if is_ajax:
                return jsonify({'success': False, 'error': err_msg}), 400
            flash(err_msg, 'error')
            return redirect(url_for('profile.edit_profile'))

        # Check for exact duplicate qualification
        existing = Education.query.filter_by(
            user_id=user_id,
            qualification_type=data['qualification_type'],
            institution_name=data['institution_name']
        ).first()
        if existing:
            err_msg = f"You already have an entry for {data['qualification_type']} at {data['institution_name']}."
            if is_ajax:
                return jsonify({'success': False, 'error': err_msg}), 400
            flash(err_msg, 'warning')
            return redirect(url_for('profile.edit_profile'))

        education = Education(
            user_id=user_id,
            qualification_type=data['qualification_type'],
            institution_name=data['institution_name'],
            board_university=data['board_university'],
            stream_specialization=data['stream_specialization'],
            start_year=data['start_year'],
            passing_year=data['passing_year'],
            marks_obtained=data['marks_obtained'],
            max_marks=data['max_marks'],
            percentage=data['percentage'],
            cgpa=data['cgpa'],
            current_status=data['current_status']
        )
        db.session.add(education)

        # Sync profile undergraduate/college details if missing
        profile = StudentProfile.query.filter_by(user_id=user_id).first()
        if profile and ("Undergraduate" in data['qualification_type'] or not profile.college):
            profile.college = data['institution_name']
            profile.degree = data['stream_specialization'] or data['qualification_type']
            if data['passing_year']:
                profile.graduation_year = data['passing_year']

        db.session.commit()
        msg = f"{data['qualification_type']} qualification added successfully!"

        if is_ajax:
            return jsonify({'success': True, 'message': msg, 'education': education.to_dict()})
        flash(msg, 'success')
        return redirect(url_for('profile.edit_profile'))

    except ValueError as ve:
        if is_ajax:
            return jsonify({'success': False, 'error': str(ve)}), 400
        flash(str(ve), 'error')
        return redirect(url_for('profile.edit_profile'))
    except Exception as e:
        db.session.rollback()
        err_msg = f"Failed to add qualification: {str(e)}"
        if is_ajax:
            return jsonify({'success': False, 'error': err_msg}), 500
        flash(err_msg, 'error')
        return redirect(url_for('profile.edit_profile'))


@profile_bp.route('/profile/education/<int:education_id>', methods=['GET'])
@login_required
def get_education(education_id):
    user_id = session['user_id']
    education = Education.query.filter_by(id=education_id, user_id=user_id).first_or_404()
    return jsonify(education.to_dict())


@profile_bp.route('/profile/education/edit/<int:education_id>', methods=['POST'])
@login_required
def edit_education(education_id):
    user_id = session['user_id']
    education = Education.query.filter_by(id=education_id, user_id=user_id).first_or_404()
    is_ajax = request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    try:
        data = _parse_education_data(request)
        if not data['qualification_type'] or not data['institution_name']:
            err_msg = "Qualification Type and Institution / School Name are required."
            if is_ajax:
                return jsonify({'success': False, 'error': err_msg}), 400
            flash(err_msg, 'error')
            return redirect(url_for('profile.edit_profile'))

        education.qualification_type = data['qualification_type']
        education.institution_name = data['institution_name']
        education.board_university = data['board_university']
        education.stream_specialization = data['stream_specialization']
        education.start_year = data['start_year']
        education.passing_year = data['passing_year']
        education.marks_obtained = data['marks_obtained']
        education.max_marks = data['max_marks']
        education.percentage = data['percentage']
        education.cgpa = data['cgpa']
        education.current_status = data['current_status']
        education.updated_at = datetime.utcnow()

        db.session.commit()
        msg = f"{education.qualification_type} details updated successfully!"

        if is_ajax:
            return jsonify({'success': True, 'message': msg, 'education': education.to_dict()})
        flash(msg, 'success')
        return redirect(url_for('profile.edit_profile'))

    except ValueError as ve:
        if is_ajax:
            return jsonify({'success': False, 'error': str(ve)}), 400
        flash(str(ve), 'error')
        return redirect(url_for('profile.edit_profile'))
    except Exception as e:
        db.session.rollback()
        err_msg = f"Failed to update qualification: {str(e)}"
        if is_ajax:
            return jsonify({'success': False, 'error': err_msg}), 500
        flash(err_msg, 'error')
        return redirect(url_for('profile.edit_profile'))


@profile_bp.route('/profile/education/delete/<int:education_id>', methods=['POST'])
@login_required
def delete_education(education_id):
    user_id = session['user_id']
    education = Education.query.filter_by(id=education_id, user_id=user_id).first_or_404()
    is_ajax = request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    qual_name = education.qualification_type
    db.session.delete(education)
    db.session.commit()
    msg = f"{qual_name} record has been removed."

    if is_ajax:
        return jsonify({'success': True, 'message': msg})
    flash(msg, 'info')
    return redirect(url_for('profile.edit_profile'))
