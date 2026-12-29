import os
import time
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from models import db
from models.job_description import JobDescription
from services.resume_parser import allowed_file, parse_resume
from routes.profile import login_required

jd_bp = Blueprint('jd', __name__)

@jd_bp.route('/jd', methods=['GET', 'POST'])
@login_required
def manage_jd():
    user_id = session['user_id']
    existing_jds = JobDescription.query.filter_by(user_id=user_id).order_by(JobDescription.created_at.desc()).all()

    if request.method == 'POST':
        company_name = request.form.get('company_name')
        job_role = request.form.get('job_role')
        input_method = request.form.get('input_method') # 'paste' or 'upload'

        if not company_name or not job_role:
            flash('Company Name and Job Role are required.', 'error')
            return redirect(request.url)

        jd_text = ""
        filename = None
        filepath = None

        if input_method == 'paste':
            jd_text = request.form.get('pasted_text', '').strip()
            if not jd_text:
                flash('Please paste the job description text.', 'error')
                return redirect(request.url)

        elif input_method == 'upload':
            if 'file' not in request.files:
                flash('No file part', 'error')
                return redirect(request.url)

            file = request.files['file']
            if file.filename == '':
                flash('No selected file', 'error')
                return redirect(request.url)

            if file and allowed_file(file.filename, current_app.config['ALLOWED_EXTENSIONS']):
                filename = secure_filename(file.filename)
                unique_filename = f"jd_{int(time.time())}_{filename}"
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)

                try:
                    file.save(filepath)
                    jd_text = parse_resume(filepath) # Reusing document parser
                    if not jd_text.strip():
                        flash('Warning: Could not extract text from the document.', 'warning')
                except Exception as e:
                    flash(f'An error occurred saving the file: {str(e)}', 'error')
                    return redirect(request.url)
            else:
                flash('Invalid file type. Only PDF and DOCX are allowed.', 'error')
                return redirect(request.url)

        # Save to DB
        new_jd = JobDescription(
            user_id=user_id,
            company_name=company_name,
            job_role=job_role,
            jd_text=jd_text,
            filename=filename,
            filepath=filepath
        )
        db.session.add(new_jd)
        db.session.commit()

        flash('Job Description saved successfully!', 'success')
        return redirect(url_for('jd.manage_jd'))

    return render_template('jd.html', jds=existing_jds)

@jd_bp.route('/jd/view/<int:jd_id>')
@login_required
def view_jd(jd_id):
    jd = JobDescription.query.get_or_404(jd_id)
    if jd.user_id != session['user_id']:
        flash('Unauthorized access', 'error')
        return redirect(url_for('jd.manage_jd'))

    return render_template('jd_view.html', jd=jd)
