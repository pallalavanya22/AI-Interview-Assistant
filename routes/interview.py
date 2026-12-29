from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db
from models.resume import Resume
from models.job_description import JobDescription
from models.interview import Interview, InterviewQuestion
from models.improvement_plan import ImprovementPlan
from services.interview_service import (
    generate_question_for_interview,
    evaluate_answer_for_interview,
    compile_performance_report
)
from services.deduplication import get_user_past_questions
from routes.profile import login_required
import json
import datetime

interview_bp = Blueprint('interview', __name__)

SUPPORTED_CATEGORIES = [
    'Technical',
    'HR',
    'Aptitude',
    'Logical Reasoning',
    'Coding',
    'Project-Based',
    'Mixed'
]

@interview_bp.route('/interview/setup', methods=['GET', 'POST'])
@login_required
def setup_interview():
    user_id = session['user_id']
    resumes = Resume.query.filter_by(user_id=user_id).order_by(Resume.uploaded_at.desc()).all()
    jds = JobDescription.query.filter_by(user_id=user_id).order_by(JobDescription.created_at.desc()).all()

    if request.method == 'POST':
        resume_id = request.form.get('resume_id')
        jd_id = request.form.get('jd_id')
        interview_type = request.form.get('interview_type', 'Technical')
        difficulty = request.form.get('difficulty', 'Medium')

        try:
            total_questions = int(request.form.get('total_questions', 5))
            if total_questions not in [5, 10, 15, 20]:
                total_questions = 5
        except (ValueError, TypeError):
            total_questions = 5

        if not resume_id or not jd_id:
            flash('Please select both a Resume and a Job Description to proceed.', 'error')
            return redirect(request.url)

        # Validate ownership
        resume = Resume.query.filter_by(id=resume_id, user_id=user_id).first()
        jd = JobDescription.query.filter_by(id=jd_id, user_id=user_id).first()

        if not resume or not jd:
            flash('Invalid Resume or Job Description selected.', 'error')
            return redirect(request.url)

        if interview_type not in SUPPORTED_CATEGORIES:
            interview_type = 'Technical'

        # Create new interview
        interview = Interview(
            user_id=user_id,
            resume_id=resume.id,
            jd_id=jd.id,
            interview_type=interview_type,
            difficulty=difficulty,
            total_questions=total_questions,
            status='in_progress',
            current_question_index=0
        )
        db.session.add(interview)
        db.session.commit()

        return redirect(url_for('interview.room', interview_id=interview.id))

    return render_template('interview_setup.html', resumes=resumes, jds=jds, categories=SUPPORTED_CATEGORIES)


@interview_bp.route('/interview/room/<int:interview_id>', methods=['GET'])
@login_required
def room(interview_id):
    interview = Interview.query.get_or_404(interview_id)

    if interview.user_id != session['user_id']:
        flash('Unauthorized access to interview.', 'error')
        return redirect(url_for('profile.dashboard'))

    if interview.status == 'completed':
        flash('This interview has been completed.', 'info')
        return redirect(url_for('interview.view_report', interview_id=interview.id))

    # Load existing questions for this interview session
    existing_questions = InterviewQuestion.query.filter_by(interview_id=interview.id).order_by(InterviewQuestion.id).all()

    if len(existing_questions) <= interview.current_question_index:
        # Generate next question with deduplication against current session + all past user sessions
        prev_qs = [q.question_text for q in existing_questions]
        user_past_qs = get_user_past_questions(user_id=session['user_id'], current_interview_id=interview.id)

        q_data = generate_question_for_interview(
            interview=interview,
            existing_session_questions=prev_qs,
            user_past_questions=user_past_qs
        )

        new_q = InterviewQuestion(
            interview_id=interview.id,
            question_text=q_data.get('question', 'Explain your background and technical experience.')
        )
        new_q.set_skills(q_data)

        db.session.add(new_q)
        db.session.commit()

        current_question = new_q
    else:
        current_question = existing_questions[interview.current_question_index]

    return render_template('interview_room.html', interview=interview, question=current_question)


@interview_bp.route('/interview/answer/<int:question_id>', methods=['POST'])
@login_required
def submit_answer(question_id):
    question = InterviewQuestion.query.get_or_404(question_id)
    interview = Interview.query.get_or_404(question.interview_id)

    if interview.user_id != session['user_id']:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('profile.dashboard'))

    user_answer = request.form.get('answer', '').strip()
    if not user_answer:
        flash('Please select or provide an answer before submitting.', 'warning')
        return redirect(url_for('interview.room', interview_id=interview.id))

    question.user_answer = user_answer
    question.answered_at = datetime.datetime.utcnow()

    # Evaluate with interview service (instant for MCQs, fast tailored evaluation for open-ended)
    evaluation = evaluate_answer_for_interview(question, user_answer, interview)

    # Store metrics
    question.correctness_score = evaluation.get('correctness', 0.0)
    question.relevance_score = evaluation.get('relevance', 0.0)
    question.overall_score = evaluation.get('overall_score', 0.0)
    question.feedback_json = json.dumps(evaluation)

    db.session.commit()

    return redirect(url_for('interview.feedback', question_id=question.id))


@interview_bp.route('/interview/feedback/<int:question_id>', methods=['GET', 'POST'])
@login_required
def feedback(question_id):
    question = InterviewQuestion.query.get_or_404(question_id)
    interview = Interview.query.get_or_404(question.interview_id)

    if interview.user_id != session['user_id']:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('profile.dashboard'))

    if request.method == 'POST':
        interview.current_question_index += 1

        if interview.current_question_index >= interview.total_questions:
            interview.status = 'completed'
            db.session.commit()
            flash('Interview Completed! Generating your personalized performance report...', 'success')
            return redirect(url_for('interview.generate_report', interview_id=interview.id))

        db.session.commit()
        return redirect(url_for('interview.room', interview_id=interview.id))

    feedback_data = json.loads(question.feedback_json) if question.feedback_json else {}
    return render_template('interview_feedback.html', interview=interview, question=question, feedback=feedback_data)


@interview_bp.route('/interview/report/<int:interview_id>/generate', methods=['GET'])
@login_required
def generate_report(interview_id):
    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != session['user_id']:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('profile.dashboard'))

    # Check if report already exists
    existing_plan = ImprovementPlan.query.filter_by(interview_id=interview.id).first()
    if existing_plan:
        return redirect(url_for('interview.view_report', interview_id=interview.id))

    questions = InterviewQuestion.query.filter_by(interview_id=interview.id).order_by(InterviewQuestion.id).all()

    # Compile performance report
    report_data = compile_performance_report(interview, questions)

    new_plan = ImprovementPlan(
        interview_id=interview.id,
        user_id=session['user_id'],
        overall_score=report_data.get('overall_score', 0.0)
    )
    new_plan.skill_scores = json.dumps(report_data.get('skill_scores', {}))
    new_plan.strong_skills = json.dumps(report_data.get('strong_skills', []))
    new_plan.weak_skills = json.dumps(report_data.get('weak_skills', []))
    new_plan.action_items = json.dumps(report_data.get('action_items', []))

    db.session.add(new_plan)
    db.session.commit()

    return redirect(url_for('interview.view_report', interview_id=interview.id))


@interview_bp.route('/interview/report/<int:interview_id>', methods=['GET'])
@login_required
def view_report(interview_id):
    interview = Interview.query.get_or_404(interview_id)
    if interview.user_id != session['user_id']:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('profile.dashboard'))

    plan = ImprovementPlan.query.filter_by(interview_id=interview.id).first()
    if not plan:
        return redirect(url_for('interview.generate_report', interview_id=interview.id))

    questions = InterviewQuestion.query.filter_by(interview_id=interview.id).order_by(InterviewQuestion.id).all()

    # Calculate detailed metrics
    total_q = len(questions)
    correct_count = sum(1 for q in questions if q.overall_score is not None and q.overall_score >= 7.0)

    return render_template(
        'interview_report.html',
        interview=interview,
        plan=plan,
        questions=questions,
        total_questions_count=total_q,
        correct_count=correct_count
    )
