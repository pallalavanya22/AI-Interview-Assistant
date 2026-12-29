from models import db
from datetime import datetime
import json

class PracticeSession(db.Model):
    __tablename__ = 'practice_sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    skill = db.Column(db.String(100), nullable=False) # Selected Domain (e.g. Python, Gen AI, SQL, etc.)
    category = db.Column(db.String(100), nullable=True) # Domain Category
    difficulty = db.Column(db.String(50), default='Intermediate') # Beginner, Intermediate, Advanced
    total_questions = db.Column(db.Integer, default=5)
    current_question_index = db.Column(db.Integer, default=0) # 0-indexed

    status = db.Column(db.String(50), default='in_progress') # in_progress, completed
    overall_score = db.Column(db.Float, nullable=True) # Average score 0-10 or 0-100
    accuracy = db.Column(db.Float, nullable=True) # Accuracy percentage (e.g. 85.0%)
    summary_json = db.Column(db.Text, nullable=True) # Full performance report JSON

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)

    # Legacy fields kept for backward compatibility
    question_text = db.Column(db.Text, nullable=True)
    user_answer = db.Column(db.Text, nullable=True)
    feedback_json = db.Column(db.Text, nullable=True)
    answered_at = db.Column(db.DateTime, nullable=True)

    user = db.relationship('User', backref=db.backref('practice_sessions', lazy=True))
    questions = db.relationship('PracticeQuestion', backref='session', lazy=True, cascade="all, delete-orphan", order_by="PracticeQuestion.question_index")

    def get_summary(self):
        if not self.summary_json:
            return {}
        try:
            return json.loads(self.summary_json)
        except Exception:
            return {}

    def get_answered_count(self):
        return sum(1 for q in self.questions if q.user_answer is not None and q.user_answer.strip() != '')

    def get_progress_percentage(self):
        total = self.total_questions or len(self.questions) or 1
        return round((self.get_answered_count() / total) * 100)


class PracticeQuestion(db.Model):
    __tablename__ = 'practice_questions'

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('practice_sessions.id'), nullable=False)
    question_index = db.Column(db.Integer, nullable=False, default=0) # 0, 1, 2, ...

    question_type = db.Column(db.String(50), default='conceptual') # 'mcq', 'technical', 'conceptual', 'scenario', 'coding'
    question_text = db.Column(db.Text, nullable=False)
    options_json = db.Column(db.Text, nullable=True) # JSON list for MCQs ["A) ...", "B) ...", "C) ...", "D) ..."]
    correct_answer = db.Column(db.Text, nullable=True) # e.g. "A" or model answer text
    explanation = db.Column(db.Text, nullable=True) # Step-by-step or conceptual explanation

    user_answer = db.Column(db.Text, nullable=True)
    is_correct = db.Column(db.Boolean, nullable=True)
    score = db.Column(db.Float, nullable=True) # 0.0 to 10.0
    feedback_json = db.Column(db.Text, nullable=True) # Full evaluation JSON
    answered_at = db.Column(db.DateTime, nullable=True)

    def get_options(self):
        if not self.options_json:
            return []
        try:
            return json.loads(self.options_json)
        except Exception:
            return []

    def set_options(self, options_list):
        self.options_json = json.dumps(options_list)

    def get_feedback(self):
        if not self.feedback_json:
            return {}
        try:
            return json.loads(self.feedback_json)
        except Exception:
            return {}

    def set_feedback(self, feedback_dict):
        self.feedback_json = json.dumps(feedback_dict)
