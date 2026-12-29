from models import db
from datetime import datetime
import json

class SkillGapAnalysis(db.Model):
    __tablename__ = 'skill_gaps'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=False)
    jd_id = db.Column(db.Integer, db.ForeignKey('job_descriptions.id'), nullable=False)

    # Store JSON strings
    matching_skills = db.Column(db.Text, nullable=False)
    missing_skills = db.Column(db.Text, nullable=False)
    priority_recommendations = db.Column(db.Text, nullable=False)
    explanation = db.Column(db.Text, nullable=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('skill_gaps', lazy=True))
    resume = db.relationship('Resume', backref=db.backref('skill_gaps', lazy=True))
    job_description = db.relationship('JobDescription', backref=db.backref('skill_gaps', lazy=True))

    def set_matching_skills(self, data_list):
        self.matching_skills = json.dumps(data_list)

    def get_matching_skills(self):
        return json.loads(self.matching_skills) if self.matching_skills else []

    def set_missing_skills(self, data_list):
        self.missing_skills = json.dumps(data_list)

    def get_missing_skills(self):
        return json.loads(self.missing_skills) if self.missing_skills else []

    def set_priority_recommendations(self, data_list):
        self.priority_recommendations = json.dumps(data_list)

    def get_priority_recommendations(self):
        return json.loads(self.priority_recommendations) if self.priority_recommendations else []
