import re
from datetime import datetime
import os

def normalize_answer(answer: str) -> str:
    """
    Normalizes a submission answer for comparison.
    - Lowercases
    - Strips leading/trailing whitespace
    - Collapses multiple spaces to single space
    """
    if not answer:
        return ""
    # Convert to string if not already
    answer = str(answer)
    answer = answer.lower().strip()
    # Replace multiple spaces with single space
    answer = re.sub(r'\s+', ' ', answer)
    return answer

def get_current_utc_time():
    """Returns current UTC timestamp"""
    return datetime.utcnow()
