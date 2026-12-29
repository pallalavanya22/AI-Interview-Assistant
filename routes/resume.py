import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from models import db
from models.resume import Resume
from services.resume_parser import allowed_file, parse_resume

resume_bp = Blueprint('resume', __name__)

from routes.profile import login_required

@resume_bp.route('/resume', methods=['GET', 'POST'])
@login_required
def upload_resume():
    user_id = session['user_id']
    existing_resumes = Resume.query.filter_by(user_id=user_id).order_by(Resume.uploaded_at.desc()).all()

    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part', 'error')
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            flash('No selected file', 'error')
            return redirect(request.url)

        if file and allowed_file(file.filename, current_app.config['ALLOWED_EXTENSIONS']):
            filename = secure_filename(file.filename)

            # Ensure upload directory exists
            os.makedirs(current_app.config['UPLOAD_FOLDER'], exist_ok=True)

            # Prevent overwriting by appending timestamp
            import time
            unique_filename = f"{int(time.time())}_{filename}"
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)

            try:
                file.save(filepath)

                # Extract text
                extracted_text = parse_resume(filepath)

                # Save to DB
                new_resume = Resume(
                    user_id=user_id,
                    filename=filename,
                    filepath=filepath,
                    extracted_text=extracted_text
                )
                db.session.add(new_resume)
                db.session.commit()

                flash('Resume uploaded and processed successfully!', 'success')
                return redirect(url_for('resume.upload_resume'))
            except Exception as e:
                flash(f'An error occurred: {str(e)}', 'error')
                return redirect(request.url)
        else:
            flash('Invalid file type. Only PDF and DOCX are allowed.', 'error')
            return redirect(request.url)

    return render_template('resume.html', resumes=existing_resumes)

@resume_bp.route('/resume/view/<int:resume_id>')
@login_required
def view_resume_text(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    if resume.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('resume.upload_resume'))

    return render_template('resume_view.html', resume=resume)
