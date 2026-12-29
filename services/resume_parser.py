import os
import PyPDF2
import docx

def allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

def extract_text_from_pdf(filepath):
    text = ""
    try:
        with open(filepath, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def extract_text_from_docx(filepath):
    text = ""
    try:
        doc = docx.Document(filepath)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX: {e}")
    return text

def clean_extracted_text(raw_text):
    """
    DATA CLEANING:
    Cleans raw extracted text by normalizing line breaks, removing non-printable
    control characters, and collapsing excessive spaces while PRESERVING
    meaningful paragraph breaks, section headings, and bullet points.
    """
    import re
    if not raw_text:
        return ""

    # Normalize Windows/Mac line endings to \n
    text = re.sub(r'\r\n|\r', '\n', raw_text)

    # Replace non-printable ASCII control characters (keep \n, \t, and standard characters)
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', text)

    # Normalize unicode bullets and dashes to standard characters
    text = re.sub(r'[\u2022\u2023\u25E6\u2043\u2219]', '• ', text)
    text = re.sub(r'[\u2013\u2014]', '-', text)

    # Collapse multiple horizontal spaces and tabs into a single space (preserving \n)
    text = re.sub(r'[ \t]+', ' ', text)

    # Collapse 3 or more consecutive newlines into 2
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text.strip()

def parse_resume(filepath):
    """Detects file type, extracts, and cleans text."""
    ext = filepath.rsplit('.', 1)[1].lower()
    raw_text = ""
    if ext == 'pdf':
        raw_text = extract_text_from_pdf(filepath)
    elif ext == 'docx':
        raw_text = extract_text_from_docx(filepath)

    # Apply data cleaning pipeline
    return clean_extracted_text(raw_text)
