# AI-Powered Adaptive Interview & Placement Readiness Assistant

## Overview
The **AI Interview Assistant** is a full-stack web application designed to help students, freshers, and job seekers prepare for job interviews. Unlike standard chatbots, this application adapts to your performance. It compares your Resume against a specific Job Description (JD), identifies skill gaps, generates targeted mock interview questions, evaluates your answers using Google Gemini AI, and provides a personalized improvement plan.

**"Every interview should help the student perform better in the next interview."**

## Features
*   **Data Extraction & Cleaning:** Parses raw Resumes (PDF/DOCX) using text extraction and applies regex-based data cleaning pipelines.
*   **Skill Gap Analytics:** The AI automatically compares your Resume to the JD to identify matching skills, missing skills, and priority recommendations.
*   **Adaptive Mock Interviews:** Generates unique, tailored questions one at a time. The system remembers your past weaknesses and dynamically tests you on them.
*   **Real-time Answer Evaluation:** After each answer, the AI provides immediate feedback, scoring you on Correctness, Relevance, Clarity, and Technical Depth.
*   **Pandas-driven KPIs & Insights:** The Dashboard aggregates performance using `pandas`, calculating metrics like Average Correctness, Average Relevance, Skill Match Average, and Most Frequent Weakness.
*   **Progress Tracking:** Visualize your overall score trends and skill-wise growth across multiple mock interviews using interactive charts.

## Tech Stack
*   **Backend & Data Processing:** Python 3.11, Flask, Pandas, Regex
*   **Database & Analytics:** SQLite, SQLAlchemy (ORM)
*   **Frontend:** HTML5, CSS3, Bootstrap 5, Jinja2 Templates, Chart.js
*   **AI Integration:** Google Gemini 1.5 Flash API (via `google-generativeai` SDK)
*   **File Parsing:** `PyPDF2` (PDFs), `python-docx` (Word Documents)

## Setup & Installation

### 1. Clone the repository
```bash
git clone <repository_url>
cd "AI Assistant"
```

### 2. Set up a Virtual Environment
```bash
python -m venv .venv
# Activate on Windows:
.\.venv\Scripts\activate
# Activate on macOS/Linux:
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Variables
Create a `.env` file in the root directory (you can copy `.env.example`).
```env
# Flask Configuration
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your_super_secret_key_here

# Google Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here
```
*(Note: If the `GEMINI_API_KEY` is missing or invalid, the app will safely fall back to local mock data so you can still test the UI).*

### 5. Run the Application
```bash
python app.py
```
Open your browser and navigate to `http://127.0.0.1:5000`.

## Project Structure
*   `app.py`: The main Flask application factory.
*   `config.py`: Configuration and environment variable loader.
*   `models/`: SQLAlchemy database models (User, Profile, Resume, JD, Interview, Practice).
*   `routes/`: Flask blueprints handling routing for auth, dashboard, interviews, and API calls.
*   `services/`: Core business logic, including Resume parsing and the Claude AI prompts.
*   `templates/`: Jinja2 HTML templates using Bootstrap for styling.
*   `uploads/`: Local directory where uploaded Resumes and JDs are safely stored.

## Security Notes
*   Passwords are securely hashed using `werkzeug.security`.
*   API keys are loaded via `python-dotenv` and are explicitly ignored in version control (`.gitignore`).
*   File uploads are restricted to `.pdf` and `.docx` extensions with a 5MB size limit.

## Future Enhancements
*   Audio/Voice question generation and transcription.
*   Exporting improvement plans to PDF.
*   PostgreSQL integration for production deployment.
