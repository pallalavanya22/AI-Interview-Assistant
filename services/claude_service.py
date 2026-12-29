import os
import json
import random

import google.generativeai as genai
from dotenv import load_dotenv
from google.api_core.exceptions import ResourceExhausted, InvalidArgument


# ============================================================
# LOAD .ENV FROM PROJECT ROOT
# ============================================================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(ENV_PATH, override=True)


# ============================================================
# GEMINI CONFIGURATION
# ============================================================

def is_gemini_configured():
    """
    Check whether Gemini API key is available.
    """

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        print("GEMINI ERROR: GEMINI_API_KEY not found")
        return False

    if api_key == "your_gemini_api_key_here":
        print("GEMINI ERROR: Placeholder API key is still being used")
        return False

    genai.configure(api_key=api_key)

    print("GEMINI: API key loaded successfully")

    return True


# ============================================================
# TEXT PREPROCESSING & TOKEN OPTIMIZATION
# ============================================================

def clean_and_truncate_text(text, max_chars=2000):
    """
    Cleans raw text and bounds character length to prevent exceeding Gemini's
    free-tier token-per-minute (TPM) limits. Removes excessive whitespace
    and empty lines while preserving core skills, experiences, and requirements.
    """
    if not text:
        return ""

    import re
    # Normalize newlines and collapse multiple blank lines
    text = re.sub(r'\r\n', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Collapse multiple spaces or tabs into a single space
    text = re.sub(r'[ \t]{2,}', ' ', text)
    text = text.strip()

    if len(text) <= max_chars:
        return text

    # Truncate cleanly at a word boundary
    truncated = text[:max_chars]
    last_space = truncated.rfind(' ')
    if last_space > int(max_chars * 0.8):
        truncated = truncated[:last_space]

    return truncated.strip()


# ============================================================
# COMMON GEMINI JSON FUNCTION
# ============================================================

def get_gemini_model_name():
    """
    Resolves the configured Gemini model name.
    Defaults to 'gemini-2.5-flash' for stable free-tier performance and fast responses.
    Can be overridden via GEMINI_MODEL in .env if desired.
    """
    return os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()


def safe_generate_json(prompt, fallback_data=None, max_output_tokens=3500):
    """
    Send prompt to Gemini and return JSON response safely.
    Provides sufficient output tokens for Gemini reasoning and complete JSON generation.
    Returns clear, structured error dict on failures instead of fake mock skills.
    """
    if fallback_data is None:
        fallback_data = {}

    if not is_gemini_configured():
        fallback_data["error"] = "Gemini API key is not configured in the root .env file."
        return fallback_data

    model_name = get_gemini_model_name()

    try:
        # Generous max_output_tokens to allow full internal thinking + complete JSON
        generation_config = {
            "temperature": 0.2,
            "response_mime_type": "application/json",
            "max_output_tokens": max_output_tokens
        }

        model = genai.GenerativeModel(
            model_name,
            system_instruction=(
                "You are an expert AI Career Coach and Technical Interviewer. "
                "Always respond ONLY with valid, complete JSON matching the requested schema. "
                "Never output conversational preamble, explanation outside JSON, or markdown delimiters."
            ),
            generation_config=generation_config
        )

        print(f"GEMINI: Sending request using model '{model_name}' (max_tokens={max_output_tokens})...")

        response = model.generate_content(prompt)

        print("GEMINI: Response received successfully")

        result_text = response.text.strip()
        print("GEMINI RAW RESPONSE (preview):", result_text[:200] + "..." if len(result_text) > 200 else result_text)

        # Robust JSON cleaning and parsing
        cleaned_text = result_text
        if cleaned_text.startswith("```json"):
            cleaned_text = cleaned_text[7:]
        elif cleaned_text.startswith("```"):
            cleaned_text = cleaned_text[3:]
        if cleaned_text.endswith("```"):
            cleaned_text = cleaned_text[:-3]
        cleaned_text = cleaned_text.strip()

        try:
            result = json.loads(cleaned_text)
        except json.JSONDecodeError:
            # Fallback: extract outermost JSON object between { and }
            start = cleaned_text.find('{')
            end = cleaned_text.rfind('}')
            if start != -1 and end != -1 and end > start:
                result = json.loads(cleaned_text[start:end+1])
            else:
                raise

        return result

    except ResourceExhausted as e:
        err_str = str(e)
        print("=" * 60)
        print(f"GEMINI RATE LIMIT REACHED (429 / ResourceExhausted) on model '{model_name}':")
        print(err_str)
        print("=" * 60)

        fallback_data["error"] = (
            "Gemini API rate limit or quota exceeded (RPM/TPM limit). "
            "Please wait 30 to 60 seconds before submitting another request."
        )
        return fallback_data

    except InvalidArgument as e:
        err_str = str(e)
        print("=" * 60)
        print(f"GEMINI ERROR: Invalid request, model name, or API key: {err_str}")
        print("=" * 60)

        fallback_data["error"] = (
            f"Gemini rejected the request with model '{model_name}'. "
            "Please verify that the model name and GEMINI_API_KEY in .env are valid."
        )
        return fallback_data

    except json.JSONDecodeError as e:
        print(f"GEMINI ERROR: JSON parsing failed: {e}")
        fallback_data["error"] = "Gemini returned a truncated or malformed JSON response. Please try again."
        return fallback_data

    except Exception as e:
        print("=" * 60)
        print("GEMINI ERROR:")
        print(repr(e))
        print("=" * 60)

        fallback_data["error"] = f"Gemini error: {str(e)}"
        return fallback_data


# ============================================================
# 1. SKILL GAP ANALYSIS
# ============================================================

def analyze_skill_gap(resume_text, jd_text):
    # Verify input text
    clean_resume = clean_and_truncate_text(resume_text, max_chars=2500)
    clean_jd = clean_and_truncate_text(jd_text, max_chars=2000)

    if not clean_resume:
        return {
            "error": "The selected resume contains no readable text. Please upload a valid PDF or DOCX file."
        }
    if not clean_jd:
        return {
            "error": "The selected job description contains no text. Please add or select a valid job description."
        }

    prompt = f"""You are an expert Career Coach and Technical Interviewer.
Compare the candidate's Resume against the Job Description.

Extract and analyze:
1. matching_skills: List of skills present in both the resume and the JD.
2. missing_skills: Important required skills present in the JD but missing/weak in the resume.
3. priority_recommendations: 2-4 actionable next steps for the candidate.
4. explanation: A concise summary of their alignment.

Return ONLY valid JSON matching this schema:
{{
    "matching_skills": ["Skill 1", "Skill 2"],
    "missing_skills": ["Skill A", "Skill B"],
    "priority_recommendations": ["Rec 1", "Rec 2"],
    "explanation": "Brief explanation"
}}

JOB DESCRIPTION:
{clean_jd}

RESUME:
{clean_resume}
"""

    return safe_generate_json(prompt, fallback_data={}, max_output_tokens=3500)


# ============================================================
# 2. GENERATE INTERVIEW QUESTION
# ============================================================

def generate_interview_question(
    jd_text,
    resume_text,
    interview_type,
    difficulty,
    previous_questions,
    previous_weaknesses=None
):
    mock_qs = [
        "What is your greatest strength and weakness?",
        "Explain a complex project you worked on.",
        f"How would you approach a {difficulty} problem in this role?"
    ]

    available_questions = [
        q for q in mock_qs
        if q not in previous_questions
    ]

    q = random.choice(
        available_questions or mock_qs
    )

    fallback = {
        "question": q,
        "skills_assessed": [
            "Communication",
            "Problem Solving"
        ]
    }

    weakness_instruction = ""
    if previous_weaknesses:
        weakness_instruction = f"Target one of these previous weak areas: {previous_weaknesses}"

    clean_resume = clean_and_truncate_text(resume_text, max_chars=1200)
    clean_jd = clean_and_truncate_text(jd_text, max_chars=1200)

    prompt = f"""You are an expert technical interviewer.
Interview Type: {interview_type} | Difficulty: {difficulty}
{weakness_instruction}

Generate ONE concise, relevant interview question based on the resume and job description.
Do not repeat: {previous_questions}

Return ONLY valid JSON:
{{
    "question": "The interview question",
    "skills_assessed": ["Skill 1", "Skill 2"]
}}

JOB DESCRIPTION:
{clean_jd}

RESUME:
{clean_resume}
"""

    return safe_generate_json(prompt, fallback, max_output_tokens=3500)


# ============================================================
# 3. EVALUATE INTERVIEW ANSWER
# ============================================================

def evaluate_interview_answer(
    question_text,
    user_answer,
    skills_assessed,
    difficulty
):

    is_bad = (
        len(user_answer.strip()) < 10
        or "don't know" in user_answer.lower()
    )

    fallback = {
        "correctness": 1 if is_bad else 8,
        "relevance": 1 if is_bad else 9,
        "completeness": 1 if is_bad else 7,
        "clarity": 2 if is_bad else 8,
        "technical_depth": 1 if is_bad else 7,
        "overall_score": 1.2 if is_bad else 7.8,

        "strengths": (
            ["None identified"]
            if is_bad
            else ["Clear explanation"]
        ),

        "weaknesses": (
            ["Answer was empty or irrelevant"]
            if is_bad
            else ["Missed edge cases"]
        ),

        "improvement_suggestions": [
            "Improve the explanation with specific examples."
        ],

        "better_answer": (
            "Provide a clear, structured and technically accurate answer."
        )
    }

    clean_answer = clean_and_truncate_text(user_answer, max_chars=1200)

    prompt = f"""
You are an expert technical interviewer.
Evaluate the candidate's answer objectively.
Difficulty: {difficulty} | Skills Assessed: {skills_assessed}

Give scores from 0 to 10 for:
- correctness
- relevance
- completeness
- clarity
- technical_depth
Then calculate overall_score.

Rules:
1. Empty, nonsensical, or completely wrong answers should receive very low scores (0-2).
2. Irrelevant answers should receive 0-2 for correctness and relevance.
3. Partially correct answers receive 4-6.
4. Excellent accurate answers receive 8-10.
5. Provide specific strengths, weaknesses, actionable suggestions, and a better answer example.

Return ONLY valid JSON:
{{
    "correctness": 8,
    "relevance": 9,
    "completeness": 7,
    "clarity": 8,
    "technical_depth": 7,
    "overall_score": 7.8,
    "strengths": ["Point 1"],
    "weaknesses": ["Point 1"],
    "improvement_suggestions": ["Action 1"],
    "better_answer": "Example answer"
}}

QUESTION:
{question_text}

CANDIDATE ANSWER:
{clean_answer}
"""

    return safe_generate_json(prompt, fallback, max_output_tokens=3500)


# ============================================================
# 4. GENERATE IMPROVEMENT PLAN
# ============================================================

def generate_improvement_plan(interview_data):

    fallback = {
        "overall_score": 6.5,
        "skill_scores": {
            "Communication": 7,
            "Problem Solving": 6
        },
        "strong_skills": ["Communication"],
        "weak_skills": ["Problem Solving"],
        "action_items": [
            "Practice more technical interview questions.",
            "Review weak technical areas.",
            "Practice explaining answers clearly."
        ]
    }

    # Compact interview data to minimize tokens
    compact_data = []
    if isinstance(interview_data, list):
        for item in interview_data:
            compact_data.append({
                "question": str(item.get("question", ""))[:120],
                "skills": item.get("skills", []),
                "score": item.get("score", 0),
                "strengths": item.get("strengths", [])[:2],
                "weaknesses": item.get("weaknesses", [])[:2]
            })
    else:
        compact_data = interview_data

    prompt = f"""You are an expert Career Coach.
Analyze the candidate's interview performance:
1. Calculate overall score (0-10).
2. Aggregate scores by skill.
3. Strong skills: score >= 7.
4. Weak skills: score < 7.
5. Provide 3-4 actionable recommendations.

Return ONLY valid JSON:
{{
    "overall_score": 7.2,
    "skill_scores": {{"SQL": 8.5, "Python": 6.0}},
    "strong_skills": ["SQL"],
    "weak_skills": ["Python"],
    "action_items": ["Action 1", "Action 2"]
}}

INTERVIEW DATA:
{json.dumps(compact_data, indent=1)}
"""

    return safe_generate_json(prompt, fallback, max_output_tokens=3500)


# ============================================================
# 5. GENERATE PRACTICE QUESTION
# ============================================================

def generate_practice_question(skill):

    fallback = {
        "question": f"Can you explain a core concept related to {skill} and how you would apply it?",
        "skills_assessed": [skill]
    }

    prompt = f"""You are an expert technical interviewer.
The candidate wants to practice: {skill}

Generate ONE medium-difficulty interview question focused on this skill.

Return ONLY valid JSON:
{{
    "question": "Interview question",
    "skills_assessed": ["{skill}"]
}}
"""

    return safe_generate_json(prompt, fallback, max_output_tokens=3500)