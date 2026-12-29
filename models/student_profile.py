from models import db
from datetime import datetime

class StudentProfile(db.Model):
    __tablename__ = 'student_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)
    college = db.Column(db.String(200))
    degree = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)
    target_role = db.Column(db.String(100))
    experience_level = db.Column(db.String(50)) # e.g. Student, Fresher, Experienced
    skills = db.Column(db.Text) # Stored as comma-separated string for now
    target_companies = db.Column(db.Text)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to user
    user = db.relationship('User', backref=db.backref('profile', uselist=False))

    def __repr__(self):
        return f"<StudentProfile user_id={self.user_id}>"
