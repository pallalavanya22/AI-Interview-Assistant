from flask import Flask, jsonify, render_template, session, redirect, url_for
from config import Config
from models import db
import os

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)

    # Import models
    from models.user import User
    from models.student_profile import StudentProfile
    from models.resume import Resume
    from models.job_description import JobDescription
    from models.skill_gap import SkillGapAnalysis
    from models.interview import Interview, InterviewQuestion
    from models.improvement_plan import ImprovementPlan
    from models.practice import PracticeSession
    from models.education import Education

    # Create tables if they don't exist
    with app.app_context():
        db.create_all()

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register Blueprints
    from routes.auth import auth_bp
    from routes.profile import profile_bp
    from routes.resume import resume_bp
    from routes.jd import jd_bp
    from routes.skill_gap import skill_gap_bp
    from routes.interview import interview_bp
    from routes.progress import progress_bp
    from routes.practice import practice_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(jd_bp)
    app.register_blueprint(skill_gap_bp)
    app.register_blueprint(interview_bp)
    app.register_blueprint(progress_bp)
    app.register_blueprint(practice_bp)

    @app.route('/')
    def index():
        if 'user_id' in session:
            return redirect(url_for('profile.dashboard'))
        return render_template('base.html')

    @app.after_request
    def set_cache_headers(response):
        # Prevent browser caching so browser back-navigation after logout cannot access protected pages
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
        return response

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
