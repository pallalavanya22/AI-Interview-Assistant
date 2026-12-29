from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db
from models.practice import PracticeSession, PracticeQuestion
from models.improvement_plan import ImprovementPlan
from routes.profile import login_required
from services.practice_service import (
    DOMAINS_CATALOG,
    DOMAINS_BY_NAME,
    CATEGORIES_LIST,
    ALLOWED_QUESTION_COUNTS,
    ALLOWED_DIFFICULTIES,
    generate_domain_questions,
    evaluate_practice_answer,
    compile_practice_summary
)
import json
from datetime import datetime

practice_bp = Blueprint('practice', __name__)

@practice_bp.route('/practice/setup', methods=['GET', 'POST'])
@login_required
def setup():
    user_id = session['user_id']

    if request.method == 'POST':
        domain = request.form.get('domain', '').strip() or request.form.get('skill', '').strip()
        difficulty = request.form.get('difficulty', 'Intermediate').strip()

        try:
            total_questions = int(request.form.get('total_questions', 10))
            if total_questions not in ALLOWED_QUESTION_COUNTS:
                total_questions = 10
        except (ValueError, TypeError):
            total_questions = 10

        if difficulty not in ALLOWED_DIFFICULTIES:
            difficulty = 'Intermediate'

        if not domain:
            flash('Please select or search for a domain to practice.', 'error')
            return redirect(request.url)

        # Get domain metadata
        domain_meta = DOMAINS_BY_NAME.get(domain, {
            "name": domain,
            "category": "Technical Practice"
        })

        # Generate the complete set of questions for this domain
        generated_questions = generate_domain_questions(
            domain_name=domain,
            difficulty=difficulty,
            count=total_questions
        )

        if not generated_questions:
            flash('Could not generate practice questions for this domain. Please try again.', 'error')
            return redirect(request.url)

        # Create the PracticeSession parent record
        practice_session = PracticeSession(
            user_id=user_id,
            skill=domain,
            category=domain_meta.get("category", "Technical Practice"),
            difficulty=difficulty,
            total_questions=len(generated_questions),
            current_question_index=0,
            status='in_progress',
            question_text=generated_questions[0]["question_text"], # for legacy queries
            created_at=datetime.utcnow()
        )
        db.session.add(practice_session)
        db.session.commit()

        # Add all individual PracticeQuestion records
        for q_data in generated_questions:
            pq = PracticeQuestion(
                session_id=practice_session.id,
                question_index=q_data["question_index"],
                question_type=q_data.get("question_type", "conceptual"),
                question_text=q_data["question_text"],
                options_json=json.dumps(q_data.get("options", [])),
                correct_answer=q_data.get("correct_answer", "A"),
                explanation=q_data.get("explanation", "")
            )
            db.session.add(pq)

        db.session.commit()
        return redirect(url_for('practice.room', session_id=practice_session.id, q=0))

    # Fetch weak skills from the latest improvement plan to suggest to the user
    latest_plan = ImprovementPlan.query.filter_by(user_id=user_id).order_by(ImprovementPlan.created_at.desc()).first()
    suggested_skills = latest_plan.get_weak_skills() if latest_plan else []

    return render_template(
        'practice_setup.html',
        domains_catalog=DOMAINS_CATALOG,
        categories=CATEGORIES_LIST,
        allowed_counts=ALLOWED_QUESTION_COUNTS,
        allowed_difficulties=ALLOWED_DIFFICULTIES,
        suggested_skills=suggested_skills
    )


@practice_bp.route('/practice/room/<int:session_id>', methods=['GET'])
@login_required
def room(session_id):
    practice_session = PracticeSession.query.get_or_404(session_id)

    if practice_session.user_id != session['user_id']:
        flash('Unauthorized access to practice session.', 'error')
        return redirect(url_for('profile.dashboard'))

    if practice_session.status == 'completed':
        return redirect(url_for('practice.summary', session_id=practice_session.id))

    # All questions for this session
    questions = PracticeQuestion.query.filter_by(session_id=practice_session.id).order_by(PracticeQuestion.question_index.asc()).all()
    if not questions:
        flash('No questions found in this practice session.', 'error')
        return redirect(url_for('practice.setup'))

    # Question index to display
    q_param = request.args.get('q', type=int)
    if q_param is not None and 0 <= q_param < len(questions):
        current_idx = q_param
        if practice_session.current_question_index != current_idx:
            practice_session.current_question_index = current_idx
            db.session.commit()
    else:
        current_idx = practice_session.current_question_index
        if current_idx >= len(questions):
            current_idx = 0

    current_question = questions[current_idx]
    domain_meta = DOMAINS_BY_NAME.get(practice_session.skill, {})

    return render_template(
        'practice_room.html',
        practice_session=practice_session,
        current_question=current_question,
        questions=questions,
        current_index=current_idx,
        total_questions=len(questions),
        domain_meta=domain_meta,
        evaluated=request.args.get('evaluated', '0')
    )


@practice_bp.route('/practice/answer/<int:session_id>/<int:question_id>', methods=['POST'])
@login_required
def submit_answer(session_id, question_id):
    practice_session = PracticeSession.query.get_or_404(session_id)
    question = PracticeQuestion.query.get_or_404(question_id)

    if practice_session.user_id != session['user_id'] or question.session_id != practice_session.id:
        flash('Unauthorized access.', 'error')
        return redirect(url_for('profile.dashboard'))

    user_answer = request.form.get('answer', '').strip()
    action = request.form.get('action', 'save_and_next').strip() # 'save', 'save_and_next', 'finish'

    if user_answer:
        # Evaluate response
        eval_result = evaluate_practice_answer(
            question_obj=question,
            user_answer=user_answer,
            domain=practice_session.skill,
            difficulty=practice_session.difficulty or "Intermediate"
        )

        question.user_answer = user_answer
        question.is_correct = eval_result.get('is_correct', False)
        question.score = eval_result.get('overall_score', 0.0)
        question.set_feedback(eval_result)
        question.answered_at = datetime.utcnow()
        db.session.commit()

    # Route based on navigation action
    if action == 'finish':
        return redirect(url_for('practice.summary', session_id=practice_session.id))

    elif action == 'save_and_next':
        next_idx = question.question_index + 1
        if next_idx < practice_session.total_questions:
            practice_session.current_question_index = next_idx
            db.session.commit()
            return redirect(url_for('practice.room', session_id=practice_session.id, q=next_idx, evaluated='1'))
        else:
            return redirect(url_for('practice.summary', session_id=practice_session.id))

    # Default stays on current question with evaluation view
    return redirect(url_for('practice.room', session_id=practice_session.id, q=question.question_index, evaluated='1'))


@practice_bp.route('/practice/navigate/<int:session_id>', methods=['POST'])
@login_required
def navigate(session_id):
    """Handles jumping to a question without submitting (Next, Previous, or Question Palette button)."""
    practice_session = PracticeSession.query.get_or_404(session_id)
    if practice_session.user_id != session['user_id']:
        flash('Unauthorized.', 'error')
        return redirect(url_for('profile.dashboard'))

    target_q = request.form.get('target_q', type=int)
    questions_count = PracticeQuestion.query.filter_by(session_id=practice_session.id).count()

    if target_q is not None and 0 <= target_q < questions_count:
        practice_session.current_question_index = target_q
        db.session.commit()
        return redirect(url_for('practice.room', session_id=practice_session.id, q=target_q))

    return redirect(url_for('practice.room', session_id=practice_session.id))


@practice_bp.route('/practice/summary/<int:session_id>', methods=['GET'])
@login_required
def summary(session_id):
    practice_session = PracticeSession.query.get_or_404(session_id)
    if practice_session.user_id != session['user_id']:
        flash('Unauthorized.', 'error')
        return redirect(url_for('profile.dashboard'))

    # Mark as completed
    if practice_session.status != 'completed':
        practice_session.status = 'completed'
        practice_session.completed_at = datetime.utcnow()

    # Compile full performance report
    report_data = compile_practice_summary(practice_session)
    practice_session.overall_score = report_data.get('overall_score_100', 0.0)
    practice_session.accuracy = report_data.get('accuracy_percentage', 0.0)
    practice_session.summary_json = json.dumps(report_data)
    db.session.commit()

    questions = PracticeQuestion.query.filter_by(session_id=practice_session.id).order_by(PracticeQuestion.question_index.asc()).all()

    return render_template(
        'practice_summary.html',
        practice_session=practice_session,
        summary=report_data,
        questions=questions
    )


@practice_bp.route('/practice/feedback/<int:session_id>', methods=['GET'])
@login_required
def feedback(session_id):
    """Legacy redirect to summary page."""
    return redirect(url_for('practice.summary', session_id=session_id))
