from models import db
from datetime import datetime

class Education(db.Model):
    __tablename__ = 'educations'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    qualification_type = db.Column(db.String(100), nullable=False)
    # Options:
    # 1. 10th / SSC
    # 2. Intermediate / 12th
    # 3. Diploma
    # 4. Undergraduate (B.Tech / B.E. / B.Sc. / B.Com. / BCA / BA)
    # 5. Postgraduate (M.Tech / MBA / MCA / M.Sc. / MA)
    # 6. Other

    institution_name = db.Column(db.String(250), nullable=False) # School / College / University Name
    board_university = db.Column(db.String(250), nullable=True) # Board / University
    stream_specialization = db.Column(db.String(150), nullable=True) # Stream / Specialization

    start_year = db.Column(db.Integer, nullable=True)
    passing_year = db.Column(db.Integer, nullable=True) # Passing Year or Expected Passing Year

    marks_obtained = db.Column(db.Float, nullable=True)
    max_marks = db.Column(db.Float, nullable=True)
    percentage = db.Column(db.Float, nullable=True) # Automatically calculated or manually entered
    cgpa = db.Column(db.Float, nullable=True) # CGPA where applicable (e.g. on 10-point scale)

    current_status = db.Column(db.String(50), default='Completed') # Completed / Pursuing

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to User
    user = db.relationship('User', backref=db.backref('educations', lazy=True, cascade="all, delete-orphan", order_by="Education.start_year.asc(), Education.passing_year.asc()"))

    def calculate_percentage(self):
        if self.marks_obtained is not None and self.max_marks is not None and self.max_marks > 0:
            if self.marks_obtained <= self.max_marks:
                self.percentage = round((self.marks_obtained / self.max_marks) * 100, 2)
        return self.percentage

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'qualification_type': self.qualification_type,
            'institution_name': self.institution_name,
            'board_university': self.board_university or '',
            'stream_specialization': self.stream_specialization or '',
            'start_year': self.start_year,
            'passing_year': self.passing_year,
            'marks_obtained': self.marks_obtained,
            'max_marks': self.max_marks,
            'percentage': self.percentage,
            'cgpa': self.cgpa,
            'current_status': self.current_status or 'Completed',
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None
        }

    def __repr__(self):
        return f"<Education id={self.id} user_id={self.user_id} qualification={self.qualification_type}>"
