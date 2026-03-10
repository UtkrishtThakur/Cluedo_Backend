from app import answers_round1, answers_round2
from app.utils import normalize_answer

def validate_submission(round_num: int, task_num: int, query_type: str, answer: str):
    """
    Validates a submission against the static answer files.
    Returns: (is_correct: bool, points_awarded: int, evidence_required: bool)
    """
    
    # Select the correct answer set
    if round_num == 1:
        answers = answers_round1.ANSWERS
    elif round_num == 2:
        answers = answers_round2.ANSWERS
    else:
        return False, 0, False

    # Check if task exists
    if task_num not in answers:
        return False, 0, False
    
    task_answers = answers[task_num]

    # Handle chatless tasks or specific query types
    # For this implementation, we assume every answer is keyed by a 'query_type' logic
    # or a generic key if the frontend sends one.
    # The prompt implies query_type is optional for chatless tasks, but 
    # the answers structure uses specific keys like IDENTIFY_USER.
    # We will assume 'query_type' matches the key in the answers dict.
    
    if query_type not in task_answers:
        # If query_type is missing or invalid, we can't validate specific sub-questions.
        # However, if the task has only one answer (no sub-keys), we might handle differently.
        # But the prompt shows { "IDENTIFY_USER": ... } so we require query_type match.
        return False, 0, False

    correct_data = task_answers[query_type]
    correct_val = normalize_answer(correct_data["value"])
    submitted_val = normalize_answer(answer)
    
    if submitted_val == correct_val:
        return True, correct_data.get("points", 0), False
    
    return False, 0, False
