from datetime import datetime
from bson.objectid import ObjectId
from app.db import sessions, submissions, chat_logs

def create_session(team_id: str):
    """
    Creates a new session for a team if not exists/active, or returns existing.
    Actually, per prompt "creates a sessions document with initial state" on login.
    If a session implies "a playthrough", we might want to check if one exists.
    For simplicity here, we create a new one or return the most recent active one?
    The prompt says "login... create a sessions document".
    To avoid wiping progress on re-login, we should check for an incomplete session.
    """
    # Check if active session exists?
    # Prompt implies persistent state: "returns current state".
    # Let's see if we can find one.
    existing = sessions.find_one({"team_id": team_id}, sort=[("start_time", -1)])
    if existing:
        return str(existing["_id"])

    new_session = {
        "team_id": team_id,
        "round": 1,
        "task": 1,
        "score": 0,
        "hints_used": 0,
        "start_time": datetime.utcnow(),
        "last_updated": datetime.utcnow(),
        "status": "active"
    }
    result = sessions.insert_one(new_session)
    return str(result.inserted_id)

def get_session_state(session_id: str):
    if not session_id:
        return None
    try:
         # session_id might be passed as str, convert to ObjectId
         return sessions.find_one({"_id": ObjectId(session_id)})
    except:
        return None

def update_score_atomic(session_id: str, points: int, advance_task: bool = False, advance_round: bool = False):
    """
    Atomically updates score and state.
    """
    update_fields = {
        "$inc": {"score": points},
        "$set": {"last_updated": datetime.utcnow()}
    }
    
    if advance_task:
        update_fields["$inc"]["task"] = 1
    
    # If we need to change rounds, logic might be more complex (reset task to 1).
    # Ideally checking max tasks per round first. Use 'set' for round/task if changing explicitly.
    if advance_round:
        update_fields["$inc"]["round"] = 1
        update_fields["$set"]["task"] = 1 # Reset task to 1 for new round

    sessions.find_one_and_update(
        {"_id": ObjectId(session_id)},
        update_fields
    )

def log_submission(session_id: str, round_num: int, task_num: int, query_type: str, 
                  answer_raw: str, answer_norm: str, correct: bool, points_awarded: int, 
                  evidence: list = None):
    doc = {
        "session_id": session_id,
        "round": round_num,
        "task": task_num,
        "query_type": query_type,
        "answer_raw": answer_raw,
        "answer_norm": answer_norm,
        "correct": correct,
        "points_awarded": points_awarded,
        "evidence": evidence or [],
        "timestamp": datetime.utcnow()
    }
    submissions.insert_one(doc)

def log_chat(session_id: str, query_type: str, query_raw: str, response_raw: str):
    doc = {
        "session_id": session_id,
        "query_type": query_type,
        "query_raw": query_raw,
        "response_raw": response_raw,
        "timestamp": datetime.utcnow()
    }
    chat_logs.insert_one(doc)
    
def deduct_hint_points(session_id: str, points: int):
    sessions.find_one_and_update(
        {"_id": ObjectId(session_id)},
        {"$inc": {"score": -points, "hints_used": 1}}
    )

