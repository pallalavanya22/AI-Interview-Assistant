from models import db
from datetime import datetime
import json

class Interview(db.Model):
    __tablename__ = 'interviews'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resume_id = db.Column(db.Integer, db.ForeignKey('resumes.id'), nullable=True)
    jd_id = db.Column(db.Integer, db.ForeignKey('job_descriptions.id'), nullable=True)

    interview_type = db.Column(db.String(50), nullable=False) # Technical, HR, Mixed
    difficulty = db.Column(db.String(50), nullable=False) # Easy, Medium, Hard
    total_questions = db.Column(db.Integer, nullable=False, default=5)
    current_question_index = db.Column(db.Integer, default=0)

    status = db.Column(db.String(50), default='in_progress') # in_progress, completed
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    user = db.relationship('User', backref=db.backref('interviews', lazy=True))
    resume = db.relationship('Resume', backref=db.backref('interviews', lazy=True))
    job_description = db.relationship('JobDescription', backref=db.backref('interviews', lazy=True))
    questions = db.relationship('InterviewQuestion', backref='interview', lazy=True, cascade="all, delete-orphan")


class InterviewQuestion(db.Model):
    __tablename__ = 'interview_questions'

    id = db.Column(db.Integer, primary_key=True)
    interview_id = db.Column(db.Integer, db.ForeignKey('interviews.id'), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    skills_assessed = db.Column(db.Text, nullable=True) # Stored as JSON string

    user_answer = db.Column(db.Text, nullable=True)

    # Evaluation metrics
    correctness_score = db.Column(db.Float, nullable=True)
    relevance_score = db.Column(db.Float, nullable=True)
    overall_score = db.Column(db.Float, nullable=True)
    feedback_json = db.Column(db.Text, nullable=True) # Full evaluation JSON

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    answered_at = db.Column(db.DateTime, nullable=True)

    def set_skills(self, data_list):
        if isinstance(data_list, dict):
            self.skills_assessed = json.dumps(data_list)
        elif isinstance(data_list, list):
            self.skills_assessed = json.dumps({"skills": data_list, "question_type": "open_ended"})
        else:
            self.skills_assessed = json.dumps({"skills": [str(data_list)], "question_type": "open_ended"})

    def get_metadata(self):
        if not self.skills_assessed:
            return {}
        try:
            data = json.loads(self.skills_assessed)
            if isinstance(data, dict):
                return data
            elif isinstance(data, list):
                return {"skills": data, "question_type": "open_ended"}
            return {}
        except Exception:
            return {}

    def get_skills(self):
        meta = self.get_metadata()
        return meta.get('skills', [])

    def get_question_type(self):
        meta = self.get_metadata()
        return meta.get('question_type', 'open_ended')

    def get_options(self):
        meta = self.get_metadata()
        return meta.get('options', [])

    def get_correct_answer(self):
        meta = self.get_metadata()
        return meta.get('correct_answer', None)

    def get_explanation(self):
        meta = self.get_metadata()
        return meta.get('explanation', '')
