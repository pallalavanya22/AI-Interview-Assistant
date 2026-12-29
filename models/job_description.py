from models import db
from datetime import datetime

class JobDescription(db.Model):
    __tablename__ = 'job_descriptions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    company_name = db.Column(db.String(255), nullable=False)
    job_role = db.Column(db.String(255), nullable=False)

    # Store either raw pasted text or extracted text from file
    jd_text = db.Column(db.Text, nullable=False)

    # Optional fields if they uploaded a file instead of pasting
    filename = db.Column(db.String(255), nullable=True)
    filepath = db.Column(db.String(500), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', backref=db.backref('job_descriptions', lazy=True))

    def __repr__(self):
        return f"<JD {self.company_name} - {self.job_role} (user_id={self.user_id})>"
