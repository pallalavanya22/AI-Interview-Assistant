import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-default-secret-key')

    basedir = os.path.abspath(os.path.dirname(__file__))
    db_path = os.path.join(basedir, 'database.db').replace('\\', '/')

    # Always resolve sqlite relative paths to the root database.db so Flask-SQLAlchemy doesn't divert to instance/
    raw_db_url = os.environ.get('DATABASE_URL')
    if raw_db_url and not raw_db_url.startswith('sqlite:///database.db') and not raw_db_url.startswith('sqlite:///instance/'):
        SQLALCHEMY_DATABASE_URI = raw_db_url
    else:
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{db_path}'

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File Upload Configuration
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024 # 5 MB max upload
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
