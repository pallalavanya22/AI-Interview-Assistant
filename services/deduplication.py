"""
Question Deduplication and Similarity Engine.
Ensures interview questions do not repeat within an interview session
or across previous interview sessions for the same user.
"""

import re
import string

STOPWORDS = {
    "a", "an", "the", "in", "on", "at", "for", "to", "of", "with", "by", "from",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "do",
    "does", "did", "and", "or", "but", "if", "then", "else", "when", "where", "why",
    "how", "all", "any", "both", "each", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very",
    "can", "will", "just", "should", "now", "tell", "me", "about", "what", "explain",
    "describe", "give", "example", "would", "approach", "problem", "role"
}

def normalize_text(text):
    """
    Normalizes question text:
    - Lowercase
    - Strip punctuation
    - Remove extra whitespace
    - Remove common question boilerplate prefix
    """
    if not text:
        return ""
    text = text.lower().strip()

    # Remove common conversational prefixes
    prefixes = [
        "can you tell me about",
        "tell me about",
        "please explain",
        "explain",
        "describe",
        "what is",
        "what are",
        "how would you",
        "how do you",
        "in your own words",
        "walk me through"
    ]
    for p in prefixes:
        if text.startswith(p):
            text = text[len(p):].strip()
            break

    # Remove punctuation
    translator = str.maketrans('', '', string.punctuation)
    text = text.translate(translator)

    # Normalize whitespace
    words = text.split()
    return " ".join(words)


def extract_keywords(text):
    """
    Extracts informative keywords from question text, removing common stopwords.
    """
    normalized = normalize_text(text)
    words = normalized.split()
    return {w for w in words if w not in STOPWORDS and len(w) > 2}


def calculate_jaccard_similarity(text1, text2):
    """
    Calculates token-based Jaccard similarity between two question texts.
    Returns float between 0.0 and 1.0.
    """
    set1 = extract_keywords(text1)
    set2 = extract_keywords(text2)

    if not set1 or not set2:
        return 0.0

    intersection = set1.intersection(set2)
    union = set1.union(set2)

    if not union:
        return 0.0

    return len(intersection) / len(union)


def is_duplicate_question(new_question, existing_questions, similarity_threshold=0.65):
    """
    Checks whether new_question is an exact or near duplicate of any question in existing_questions.

    Returns:
        (is_dup: bool, matching_question: str or None)
    """
    norm_new = normalize_text(new_question)
    if not norm_new:
        return False, None

    for existing in existing_questions:
        if not existing:
            continue

        norm_existing = normalize_text(existing)

        # Exact normalized match
        if norm_new == norm_existing:
            return True, existing

        # Substring containment for long questions
        if len(norm_new) > 20 and (norm_new in norm_existing or norm_existing in norm_new):
            return True, existing

        # Jaccard keyword similarity check
        sim = calculate_jaccard_similarity(new_question, existing)
        if sim >= similarity_threshold:
            return True, existing

    return False, None


def get_user_past_questions(user_id, current_interview_id=None, limit=200):
    """
    Retrieves all past question texts for a given user from the database
    to ensure cross-session deduplication.
    """
    from models.interview import Interview, InterviewQuestion
    try:
        query = InterviewQuestion.query.join(Interview).filter(Interview.user_id == user_id)
        if current_interview_id:
            # Exclude or include: we want all questions ever asked to this user
            pass
        past_qs = query.order_by(InterviewQuestion.id.desc()).limit(limit).all()
        return [q.question_text for q in past_qs if q.question_text]
    except Exception as e:
        print(f"Warning: Could not fetch user past questions: {e}")
        return []
