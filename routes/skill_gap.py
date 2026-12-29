import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db
from models.resume import Resume
from models.job_description import JobDescription
from models.skill_gap import SkillGapAnalysis
from services.claude_service import analyze_skill_gap
from routes.profile import login_required

skill_gap_bp = Blueprint('skill_gap', __name__)

@skill_gap_bp.route('/skill-gap', methods=['GET', 'POST'])
@login_required
def setup_analysis():
    user_id = session['user_id']

    # Fetch user's resources
    resumes = Resume.query.filter_by(user_id=user_id).order_by(Resume.uploaded_at.desc()).all()
    jds = JobDescription.query.filter_by(user_id=user_id).order_by(JobDescription.created_at.desc()).all()
    analyses = SkillGapAnalysis.query.filter_by(user_id=user_id).order_by(SkillGapAnalysis.created_at.desc()).all()

    if request.method == 'POST':
        resume_id = request.form.get('resume_id')
        jd_id = request.form.get('jd_id')

        if not resume_id or not jd_id:
            flash('Please select both a Resume and a Job Description.', 'error')
            return redirect(request.url)

        resume = Resume.query.get(resume_id)
        jd = JobDescription.query.get(jd_id)

        if not resume or not jd:
            flash('Selected Resume or Job Description could not be found. Please select again.', 'error')
            return redirect(request.url)

        # Basic security check
        if resume.user_id != user_id or jd.user_id != user_id:
            flash('Unauthorized access.', 'error')
            return redirect(request.url)

        # Validate that resume and JD have readable text
        if not resume.extracted_text or not resume.extracted_text.strip():
            flash(f"Resume '{resume.filename}' has no extractable text. Please upload a readable PDF or DOCX file.", 'error')
            return redirect(request.url)

        if not jd.jd_text or not jd.jd_text.strip():
            flash(f"Job Description '{jd.company_name} - {jd.job_role}' is empty. Please provide job requirements text.", 'error')
            return redirect(request.url)

        # Check for genuine existing analysis
        force_refresh = request.form.get('force_refresh') == 'true'
        existing_analysis = SkillGapAnalysis.query.filter_by(
            user_id=user_id,
            resume_id=resume.id,
            jd_id=jd.id
        ).order_by(SkillGapAnalysis.created_at.desc()).first()

        # Only reuse if it is a GENUINE analysis (not mock/fallback/corrupt)
        is_genuine = False
        if existing_analysis:
            expl = existing_analysis.explanation or ""
            ms = existing_analysis.matching_skills or ""
            if "Mock Skill" not in ms and "Unable to analyze" not in ms and "ANTHROPIC" not in expl and "fallback" not in expl.lower():
                is_genuine = True

        if is_genuine and not force_refresh:
            flash('Loaded existing analysis for this Resume and Job Description. (Check "Force fresh AI analysis" if you want a new run).', 'info')
            return redirect(url_for('skill_gap.view_analysis', analysis_id=existing_analysis.id))

        # Call Gemini AI Service (single optimized request)
        result = analyze_skill_gap(resume.extracted_text, jd.jd_text)

        if "error" in result:
            flash(f"AI Analysis Failed: {result['error']}", 'error')
            return redirect(request.url)

        # Validate that genuine skills were returned
        matching = result.get('matching_skills', [])
        missing = result.get('missing_skills', [])
        if not matching and not missing:
            flash("AI analysis returned an empty result. Please try again.", 'error')
            return redirect(request.url)

        # Save genuine analysis to DB
        analysis = SkillGapAnalysis(
            user_id=user_id,
            resume_id=resume.id,
            jd_id=jd.id,
            explanation=result.get('explanation', '')
        )
        analysis.set_matching_skills(matching)
        analysis.set_missing_skills(missing)
        analysis.set_priority_recommendations(result.get('priority_recommendations', []))

        db.session.add(analysis)
        db.session.commit()

        flash('Skill gap analysis completed successfully with Google Gemini!', 'success')
        return redirect(url_for('skill_gap.view_analysis', analysis_id=analysis.id))

    return render_template('skill_gap_setup.html', resumes=resumes, jds=jds, analyses=analyses)

@skill_gap_bp.route('/skill-gap/view/<int:analysis_id>')
@login_required
def view_analysis(analysis_id):
    analysis = SkillGapAnalysis.query.get_or_404(analysis_id)
    if analysis.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('skill_gap.setup_analysis'))

    return render_template('skill_gap_result.html', analysis=analysis)
