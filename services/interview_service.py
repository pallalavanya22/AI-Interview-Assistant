"""
Interview Management Service.
Handles personalized question selection, category enforcement,
cross-session deduplication, instant MCQ evaluation, open-ended evaluation,
and student improvement reporting.
"""

import random
import re
import json
from services.question_bank import (
    TECHNICAL_QUESTIONS,
    HR_QUESTIONS,
    APTITUDE_QUESTIONS,
    LOGICAL_REASONING_QUESTIONS,
    CODING_QUESTIONS,
    PROJECT_QUESTION_TEMPLATES
)
from services.deduplication import is_duplicate_question, get_user_past_questions
from services.claude_service import safe_generate_json, clean_and_truncate_text

KNOWN_SKILLS = [
    "Python", "SQL", "Pandas", "NumPy", "Scikit-learn", "Machine Learning",
    "Java", "C++", "C", "JavaScript", "React", "Node.js", "HTML", "CSS",
    "Excel", "Power BI", "Tableau", "Statistics", "Data Cleaning", "Data Analytics",
    "Operating Systems", "Computer Networks", "DBMS", "Git", "REST APIs", "AWS"
]


def extract_skills_from_text(text):
    """Identifies known technical skills present in text."""
    if not text:
        return []
    found = []
    text_lower = text.lower()
    for skill in KNOWN_SKILLS:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found.append(skill)
    return found


def extract_resume_projects(resume_text):
    """
    Extracts project titles and descriptions from candidate resume text.
    Returns list of dicts: [{'title': '...', 'description': '...'}]
    """
    if not resume_text:
        return []

    projects = []
    lines = [line.strip() for line in resume_text.split('\n') if line.strip()]

    # Find project section
    project_section = False
    current_title = ""
    current_desc = []

    for line in lines:
        upper = line.upper()
        if any(h in upper for h in ["PROJECTS", "PROJECT WORK", "ACADEMIC PROJECTS", "KEY PROJECTS"]):
            project_section = True
            continue
        elif project_section and any(h in upper for h in ["EDUCATION", "EXPERIENCE", "CERTIFICATIONS", "SKILLS", "INTERNSHIP"]):
            if current_title:
                projects.append({"title": current_title, "description": " ".join(current_desc)})
            break

        if project_section:
            # Bullet point or header heuristic
            if line.startswith(('-', '•', '*')) or (len(line) < 60 and not line.endswith('.')):
                clean_line = line.lstrip('-•* ').strip()
                if clean_line:
                    if not current_title:
                        current_title = clean_line
                    else:
                        current_desc.append(clean_line)
            else:
                current_desc.append(line)

    if current_title and not any(p['title'] == current_title for p in projects):
        projects.append({"title": current_title, "description": " ".join(current_desc)})

    # Fallback heuristic: search for common project keywords in resume
    if not projects:
        for line in lines:
            if any(k in line.lower() for k in ["project", "developed", "built", "implemented", "system", "app"]):
                if len(line) < 80:
                    projects.append({"title": line.strip("-•* "), "description": line})
                    if len(projects) >= 3:
                        break

    return projects


def generate_question_for_interview(interview, existing_session_questions, user_past_questions):
    """
    Generates a unique, category-relevant, personalized question for an interview session.
    Strictly follows category guidelines and prevents duplicate questions.
    """
    category = interview.interview_type or "Technical"
    difficulty = interview.difficulty or "Medium"

    # Combined history for deduplication
    all_past_questions = list(existing_session_questions) + list(user_past_questions)

    # --------------------------------------------------------------------------
    # 1. APTITUDE CATEGORY (Instant MCQ)
    # --------------------------------------------------------------------------
    if category == "Aptitude":
        pool = [q for q in APTITUDE_QUESTIONS if q.get("difficulty") == difficulty] or APTITUDE_QUESTIONS
        random.shuffle(pool)
        for item in pool:
            is_dup, _ = is_duplicate_question(item["question"], all_past_questions)
            if not is_dup:
                return {
                    "question": item["question"],
                    "skills_assessed": [item.get("topic", "Aptitude"), "Problem Solving"],
                    "question_type": "mcq",
                    "options": item["options"],
                    "correct_answer": item["correct_answer"],
                    "explanation": item["explanation"]
                }
        # If all in pool used, pick least recently asked
        item = pool[0]
        return {
            "question": item["question"],
            "skills_assessed": [item.get("topic", "Aptitude"), "Problem Solving"],
            "question_type": "mcq",
            "options": item["options"],
            "correct_answer": item["correct_answer"],
            "explanation": item["explanation"]
        }

    # --------------------------------------------------------------------------
    # 2. LOGICAL REASONING CATEGORY (Instant MCQ)
    # --------------------------------------------------------------------------
    if category == "Logical Reasoning":
        pool = [q for q in LOGICAL_REASONING_QUESTIONS if q.get("difficulty") == difficulty] or LOGICAL_REASONING_QUESTIONS
        random.shuffle(pool)
        for item in pool:
            is_dup, _ = is_duplicate_question(item["question"], all_past_questions)
            if not is_dup:
                return {
                    "question": item["question"],
                    "skills_assessed": [item.get("topic", "Logical Reasoning"), "Analytical Thinking"],
                    "question_type": "mcq",
                    "options": item["options"],
                    "correct_answer": item["correct_answer"],
                    "explanation": item["explanation"]
                }
        item = pool[0]
        return {
            "question": item["question"],
            "skills_assessed": [item.get("topic", "Logical Reasoning"), "Analytical Thinking"],
            "question_type": "mcq",
            "options": item["options"],
            "correct_answer": item["correct_answer"],
            "explanation": item["explanation"]
        }

    # --------------------------------------------------------------------------
    # 3. HR / BEHAVIORAL CATEGORY
    # --------------------------------------------------------------------------
    if category == "HR":
        pool = [q for q in HR_QUESTIONS if q.get("difficulty") == difficulty] or HR_QUESTIONS
        random.shuffle(pool)
        for item in pool:
            is_dup, _ = is_duplicate_question(item["question"], all_past_questions)
            if not is_dup:
                return {
                    "question": item["question"],
                    "skills_assessed": ["Communication", item.get("skill", "Behavioral Competence")],
                    "question_type": "open_ended",
                    "options": [],
                    "correct_answer": None,
                    "explanation": "Use the STAR method (Situation, Task, Action, Result) with clear, professional examples."
                }
        # Fallback to unseen item from entire HR bank
        for item in HR_QUESTIONS:
            is_dup, _ = is_duplicate_question(item["question"], all_past_questions)
            if not is_dup:
                return {
                    "question": item["question"],
                    "skills_assessed": ["Communication", item.get("skill", "Behavioral Competence")],
                    "question_type": "open_ended",
                    "options": [],
                    "correct_answer": None,
                    "explanation": "Use the STAR method with clear examples."
                }
        return {
            "question": "Tell me about a challenging professional or academic situation you faced and how you resolved it.",
            "skills_assessed": ["Communication", "Problem Solving"],
            "question_type": "open_ended",
            "options": [],
            "correct_answer": None,
            "explanation": "Use the STAR method."
        }

    # --------------------------------------------------------------------------
    # 4. CODING CATEGORY
    # --------------------------------------------------------------------------
    if category == "Coding":
        pool = [q for q in CODING_QUESTIONS if q.get("difficulty") == difficulty] or CODING_QUESTIONS
        random.shuffle(pool)
        for item in pool:
            is_dup, _ = is_duplicate_question(item["question"], all_past_questions)
            if not is_dup:
                return {
                    "question": item["question"],
                    "skills_assessed": [item.get("topic", "DSA"), "Problem Solving", "Coding"],
                    "question_type": "code",
                    "options": [],
                    "correct_answer": None,
                    "explanation": "Analyze constraints, describe time/space complexity, and write clean, structured code."
                }
        item = pool[0]
        return {
            "question": item["question"],
            "skills_assessed": [item.get("topic", "DSA"), "Problem Solving", "Coding"],
            "question_type": "code",
            "options": [],
            "correct_answer": None,
            "explanation": "Provide algorithm and code implementation."
        }

    # --------------------------------------------------------------------------
    # 5. PROJECT-BASED CATEGORY
    # --------------------------------------------------------------------------
    if category == "Project-Based":
        resume_text = interview.resume.extracted_text if interview.resume else ""
        projects = extract_resume_projects(resume_text)

        if projects:
            # Pick a project
            proj = random.choice(projects)
            proj_name = proj.get("title", "your major project")
            # Pick a template
            template = random.choice(PROJECT_QUESTION_TEMPLATES)
            tech_skills = extract_skills_from_text(resume_text)
            tech_str = ", ".join(tech_skills[:4]) if tech_skills else "the chosen tech stack"

            q_text = template["question"].replace("{project_name}", proj_name).replace("{tech_stack}", tech_str)
            is_dup, _ = is_duplicate_question(q_text, all_past_questions)
            if not is_dup:
                return {
                    "question": q_text,
                    "skills_assessed": ["Project Architecture", "Technical Communication", "Problem Solving"],
                    "question_type": "open_ended",
                    "options": [],
                    "correct_answer": None,
                    "explanation": f"Detail your role, technical decisions, and concrete challenges in {proj_name}."
                }
        # Fallback to robust project question
        proj_questions = [
            "Walk me through the architecture and database design of the most technically challenging project listed on your resume.",
            "In your projects, what was the most difficult bug or bottleneck you personally diagnosed and fixed? What tools or methods did you use?",
            "How did you test, validate, and verify that your project was working correctly and producing accurate results?",
            "If you had to re-build your main project today with 10x higher user scale, what architectural changes would you implement?"
        ]
        for q_text in proj_questions:
            is_dup, _ = is_duplicate_question(q_text, all_past_questions)
            if not is_dup:
                return {
                    "question": q_text,
                    "skills_assessed": ["System Design", "Practical Application", "Problem Solving"],
                    "question_type": "open_ended",
                    "options": [],
                    "correct_answer": None,
                    "explanation": "Provide concrete technical details and metrics."
                }

    # --------------------------------------------------------------------------
    # 6. TECHNICAL CATEGORY (Default)
    # --------------------------------------------------------------------------
    # Check matching skills from JD and Resume
    jd_text = interview.job_description.jd_text if interview.job_description else ""
    resume_text = interview.resume.extracted_text if interview.resume else ""
    jd_skills = extract_skills_from_text(jd_text)
    resume_skills = extract_skills_from_text(resume_text)
    target_skills = list(set(jd_skills + resume_skills))

    # Try matching question from TECHNICAL_QUESTIONS bank first
    if target_skills:
        skill_matched_pool = [
            q for q in TECHNICAL_QUESTIONS
            if any(s.lower() in q.get("skill", "").lower() or s.lower() in q.get("topic", "").lower() for s in target_skills)
            and (q.get("difficulty") == difficulty or difficulty == "Mixed")
        ]
        random.shuffle(skill_matched_pool)
        for item in skill_matched_pool:
            is_dup, _ = is_duplicate_question(item["question"], all_past_questions)
            if not is_dup:
                return {
                    "question": item["question"],
                    "skills_assessed": [item.get("skill", "Technical Knowledge"), "Problem Solving"],
                    "question_type": "open_ended",
                    "options": [],
                    "correct_answer": None,
                    "explanation": "Provide technically precise explanations with examples."
                }

    # General technical question pool matching difficulty
    tech_pool = [q for q in TECHNICAL_QUESTIONS if q.get("difficulty") == difficulty] or TECHNICAL_QUESTIONS
    random.shuffle(tech_pool)
    for item in tech_pool:
        is_dup, _ = is_duplicate_question(item["question"], all_past_questions)
        if not is_dup:
            return {
                "question": item["question"],
                "skills_assessed": [item.get("skill", "Technical Knowledge"), "Problem Solving"],
                "question_type": "open_ended",
                "options": [],
                "correct_answer": None,
                "explanation": "Provide clear technical definitions and real-world examples."
            }

    # --------------------------------------------------------------------------
    # 7. GEMINI AI FALLBACK GENERATOR (When pool is exhausted or custom JD requested)
    # --------------------------------------------------------------------------
    recent_avoid = [q[:80] for q in all_past_questions[-10:]]
    prompt = f"""You are an expert interviewer conducting a {category} interview at {difficulty} level.
Candidate target role: {interview.job_description.job_role if interview.job_description else 'Software / Data Specialist'}
Key skills: {target_skills[:5]}

Generate ONE concise, highly specific {category} interview question.
Strict rules:
- Category MUST strictly be {category}.
- Do NOT repeat or rephrase: {recent_avoid}
- Return ONLY valid JSON:
{{
    "question": "The question text",
    "skills_assessed": ["Skill 1", "Skill 2"]
}}
"""
    ai_result = safe_generate_json(prompt, fallback_data={}, max_output_tokens=3500)
    q_text = ai_result.get("question")
    if q_text:
        is_dup, _ = is_duplicate_question(q_text, all_past_questions)
        if not is_dup:
            return {
                "question": q_text,
                "skills_assessed": ai_result.get("skills_assessed", [category]),
                "question_type": "open_ended",
                "options": [],
                "correct_answer": None,
                "explanation": "Provide structured, technically sound answers."
            }

    # Ultimate fallback
    return {
        "question": f"Explain a core concept in {target_skills[0] if target_skills else 'your domain'} and how you apply it in practical projects.",
        "skills_assessed": target_skills[:2] or ["Technical Knowledge"],
        "question_type": "open_ended",
        "options": [],
        "correct_answer": None,
        "explanation": "Provide clear technical details."
    }


def evaluate_answer_for_interview(question, user_answer, interview):
    """
    Evaluates a candidate's answer.
    - If question is MCQ (Aptitude/Logical Reasoning): instant local evaluation (<2ms).
    - If question is open-ended: evaluates via concise Gemini prompt with strict rubric.
    """
    clean_ans = user_answer.strip()
    q_type = question.get_question_type()

    # --------------------------------------------------------------------------
    # 1. INSTANT MCQ EVALUATION (Zero Latency)
    # --------------------------------------------------------------------------
    if q_type == "mcq":
        correct_opt = question.get_correct_answer() or "A"
        # User answer might be "A" or "A) 20%" or "Option A"
        user_choice = clean_ans[:1].upper()
        if len(clean_ans) >= 2 and clean_ans[0].upper() in ["A", "B", "C", "D"]:
            user_choice = clean_ans[0].upper()

        is_correct = (user_choice == correct_opt.upper())
        explanation = question.get_explanation() or "Step-by-step mathematical/logical deduction."

        if is_correct:
            return {
                "overall_score": 10.0,
                "correctness": 10.0,
                "relevance": 10.0,
                "completeness": 10.0,
                "clarity": 10.0,
                "technical_depth": 10.0,
                "strengths": [
                    f"Selected correct option ({correct_opt}).",
                    "Demonstrated accurate logical/numerical reasoning."
                ],
                "weaknesses": [],
                "improvement_suggestions": [
                    "Excellent deduction! Review the solution below to verify if shortcut techniques can save additional time."
                ],
                "better_answer": f"Correct Option: {correct_opt}\n\nSolution Details:\n{explanation}"
            }
        else:
            return {
                "overall_score": 0.0,
                "correctness": 0.0,
                "relevance": 7.0,
                "completeness": 5.0,
                "clarity": 6.0,
                "technical_depth": 3.0,
                "strengths": ["Attempted the question."],
                "weaknesses": [
                    f"Selected option {user_choice}, but the correct option is {correct_opt}."
                ],
                "improvement_suggestions": [
                    "Carefully examine the calculation steps and formulas in the solution below to avoid similar errors."
                ],
                "better_answer": f"Correct Option: {correct_opt}\n\nSolution Details:\n{explanation}"
            }

    # --------------------------------------------------------------------------
    # 2. OPEN-ENDED ANSWER EVALUATION
    # --------------------------------------------------------------------------
    # Check for empty / frivolous answer
    if len(clean_ans) < 8 or clean_ans.lower() in ["idk", "dont know", "don't know", "no idea", "pass"]:
        return {
            "overall_score": 1.0,
            "correctness": 1.0,
            "relevance": 1.0,
            "completeness": 1.0,
            "clarity": 2.0,
            "technical_depth": 1.0,
            "strengths": ["None identified."],
            "weaknesses": ["Answer was empty, incomplete, or declined to address the question."],
            "improvement_suggestions": [
                "Even when unsure, frame your thought process, state what you know, or outline your problem-solving approach."
            ],
            "better_answer": "A structured answer should define the core concept, explain how it operates in practice, and provide a concrete example or tradeoff."
        }

    # Fast Gemini Evaluation
    category = interview.interview_type or "Technical"
    difficulty = interview.difficulty or "Medium"
    skills = question.get_skills() or [category]

    prompt = f"""You are an objective hiring manager evaluating a candidate's {category} interview answer.
Difficulty: {difficulty} | Skills: {skills}

QUESTION:
{question.question_text}

CANDIDATE ANSWER:
{clean_and_truncate_text(clean_ans, max_chars=1200)}

EVALUATION RUBRIC:
- Technical accuracy & conceptual depth (0-10)
- Relevance to question (0-10)
- Completeness and clarity (0-10)
- Calculate realistic overall_score (0.0 - 10.0). Do NOT inflate scores for verbose or keyword-stuffed incorrect answers.

Return ONLY valid JSON matching this schema:
{{
    "overall_score": 7.5,
    "correctness": 7.5,
    "relevance": 8.0,
    "completeness": 7.0,
    "clarity": 8.0,
    "technical_depth": 7.0,
    "strengths": ["Point 1", "Point 2"],
    "weaknesses": ["Missing point 1"],
    "improvement_suggestions": ["Actionable tip 1"],
    "better_answer": "A concise, high-scoring model answer"
}}
"""
    fallback_eval = {
        "overall_score": 6.5,
        "correctness": 6.5,
        "relevance": 7.0,
        "completeness": 6.0,
        "clarity": 7.0,
        "technical_depth": 6.0,
        "strengths": ["Answer demonstrates understanding of the general context."],
        "weaknesses": ["Could include more specific technical terminology or concrete real-world examples."],
        "improvement_suggestions": ["Structure your response using: Definition -> Mechanism -> Concrete Example -> Tradeoff."],
        "better_answer": "Begin with a clear definition, walk through the technical mechanism or workflow, and provide a real-world scenario."
    }

    eval_result = safe_generate_json(prompt, fallback_data=fallback_eval, max_output_tokens=3500)
    # Ensure all required keys exist
    for k, v in fallback_eval.items():
        if k not in eval_result:
            eval_result[k] = v

    return eval_result


def compile_performance_report(interview, questions):
    """
    Compiles final interview performance metrics, category breakdown,
    identifies strong/weak skills, and generates personalized next steps.
    """
    if not questions:
        return {
            "overall_score": 0.0,
            "skill_scores": {},
            "strong_skills": [],
            "weak_skills": [],
            "action_items": ["Complete an interview session to generate tailored recommendations."]
        }

    total_score = 0.0
    valid_count = 0
    skill_aggregates = {}

    for q in questions:
        score = q.overall_score if q.overall_score is not None else 0.0
        total_score += score
        valid_count += 1

        q_skills = q.get_skills() or [interview.interview_type or "General"]
        for s in q_skills:
            if s not in skill_aggregates:
                skill_aggregates[s] = []
            skill_aggregates[s].append(score)

    avg_score = (total_score / valid_count) if valid_count > 0 else 0.0

    # Calculate skill scores
    skill_scores = {}
    strong_skills = []
    weak_skills = []

    for skill, scores in skill_aggregates.items():
        skill_avg = round(sum(scores) / len(scores), 1)
        skill_scores[skill] = skill_avg
        if skill_avg >= 7.0:
            strong_skills.append(skill)
        else:
            weak_skills.append(skill)

    # Actionable items tailored to performance
    action_items = []
    if weak_skills:
        for w in weak_skills[:3]:
            if "SQL" in w:
                action_items.append("Practice advanced SQL drills: Window functions (RANK, ROW_NUMBER), complex subqueries, and execution plan indexing.")
            elif "Python" in w:
                action_items.append("Strengthen core Python fundamentals: Decorators, generators, memory management, and dictionary/list optimizations.")
            elif "Aptitude" in w or "Problem Solving" in w:
                action_items.append("Solve 15-20 numerical aptitude problems daily focusing on Percentages, Ratios, and Time-Work formulas.")
            elif "Communication" in w or "HR" in w:
                action_items.append("Structure behavioral responses using the STAR method (Situation, Task, Action, Result) with measurable metrics.")
            elif "DSA" in w or "Coding" in w:
                action_items.append("Practice 2 LeetCode-style problems daily focusing on Two Pointers, Sliding Window, and Hash Maps.")
            else:
                action_items.append(f"Review core fundamentals and practical applications of {w}.")
    else:
        action_items.append("Excellent performance across all assessed areas! Focus on system scalability and mock coding under timed conditions.")

    action_items.append("Review feedback on each individual question to refine explanations and minimize technical gaps.")

    return {
        "overall_score": round(avg_score, 1),
        "skill_scores": skill_scores,
        "strong_skills": strong_skills,
        "weak_skills": weak_skills,
        "action_items": action_items
    }
