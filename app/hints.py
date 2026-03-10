from app.state import deduct_hint_points

# Static hint definitions (Round 1 examples)
# Should be populated from design docs
HINTS_ROUND1 = {
    1: {
        "soft": {"text": "Look closely at the user list.", "cost": 2},
        "mid": {"text": "Search for the specific directory structure mentioned.", "cost": 5},
        "direct": {"text": "The answer is related to 'VPN tunnel'.", "cost": 10}
    },
    2: {
        "soft": {"text": "Placeholder hint soft", "cost": 2},
        "mid": {"text": "Placeholder hint mid", "cost": 5},
        "direct": {"text": "Placeholder hint direct", "cost": 10}
    }
    # ... more tasks
}

HINTS_ROUND2 = {
    # ... placeholders
    1: {
        "soft": {"text": "Placeholder hint soft", "cost": 2},
        "mid": {"text": "Placeholder hint mid", "cost": 5},
        "direct": {"text": "Placeholder hint direct", "cost": 10}
    }
}

def get_hint(session_id: str, round_num: int, task_num: int, tier: str):
    """
    Returns hint text and deducts points.
    """
    if round_num == 1:
        hints = HINTS_ROUND1
    elif round_num == 2:
        hints = HINTS_ROUND2
    else:
        return None, 0

    if task_num not in hints:
        return "No hints available for this task.", 0
    
    task_hints = hints[task_num]
    if tier not in task_hints:
        return "Invalid hint tier.", 0
    
    hint_data = task_hints[tier]
    
    # Deduct points
    deduct_hint_points(session_id, hint_data["cost"])
    
    return hint_data["text"], hint_data["cost"]

from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from app.auth import decode_token
from app.state import get_session_state

router = APIRouter()

class HintRequest(BaseModel):
    session_id: str
    hint_tier: str # "soft", "mid", "direct"

@router.post("/hint")
async def request_hint(req: HintRequest, authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing token")
    
    token = authorization.split(" ")[1] if " " in authorization else authorization
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    session = get_session_state(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
        
    if session["team_id"] != payload["team_id"]:
        raise HTTPException(status_code=403, detail="Session does not belong to team")

    hint_text, cost = get_hint(req.session_id, session["round"], session["task"], req.hint_tier)
    
    if not hint_text:
        raise HTTPException(status_code=400, detail="Hint not available")
        
    return {"hint": hint_text, "cost": cost, "tier": req.hint_tier}
