from models import db
from datetime import datetime
import json

class ImprovementPlan(db.Model):
    __tablename__ = 'improvement_plans'

    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey('interviews.id'), nullable=False, unique=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    overall_score = db.Column(db.Float, nullable=False)

    # Store JSON strings
    skill_scores = db.Column(db.Text, nullable=False) # e.g. {"SQL": 85, "Python": 60}
    strong_skills = db.Column(db.Text, nullable=False)
    weak_skills = db.Column(db.Text, nullable=False)
    action_items = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('improvement_plans', lazy=True))
    interview = db.relationship('Interview', backref=db.backref('improvement_plan', uselist=False))

    def get_skill_scores(self):
        return json.loads(self.skill_scores) if self.skill_scores else {}

    def get_strong_skills(self):
        return json.loads(self.strong_skills) if self.strong_skills else []

    def get_weak_skills(self):
        return json.loads(self.weak_skills) if self.weak_skills else []

    def get_action_items(self):
        return json.loads(self.action_items) if self.action_items else []
