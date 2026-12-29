from flask import Blueprint, render_template, session, redirect, url_for
from models.interview import Interview
from models.improvement_plan import ImprovementPlan
from routes.profile import login_required
import json

progress_bp = Blueprint('progress', __name__)

@progress_bp.route('/history')
@login_required
def history():
    user_id = session['user_id']
    interviews = Interview.query.filter_by(user_id=user_id, status='completed').order_by(Interview.created_at.desc()).all()
    return render_template('history.html', interviews=interviews)

@progress_bp.route('/progress')
@login_required
def progress_tracking():
    user_id = session['user_id']

    # Get all completed plans ordered chronologically
    plans = ImprovementPlan.query.filter_by(user_id=user_id).order_by(ImprovementPlan.created_at.asc()).all()

    labels = []
    overall_scores = []
    skill_history = {}

    for i, plan in enumerate(plans):
        labels.append(f"Attempt {i+1}")
        overall_scores.append(plan.overall_score)

        scores = plan.get_skill_scores()
        for skill, score in scores.items():
            if skill not in skill_history:
                skill_history[skill] = [None] * len(plans)
            skill_history[skill][i] = score

    return render_template('progress.html',
                           labels=json.dumps(labels),
                           overall_scores=json.dumps(overall_scores),
                           skill_history=json.dumps(skill_history),
                           total_interviews=len(plans))
