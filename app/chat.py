from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from app.auth import decode_token
from app.state import get_session_state, log_chat
from app.db import sessions

router = APIRouter()

class ChatRequest(BaseModel):
    session_id: str
    query: str

# Allowed query types map (Task -> [Types])
ALLOWED_QUERIES = {
    1: ["CONFIRM_EVENT", "IDENTIFY_USER", "IDENTIFY_DIRECTORY", "IDENTIFY_TRANSFER_METHOD"],
    2: ["CHECK_TIMELINE", "DETECT_ANOMALY", "IDENTIFY_EDITOR"],
    3: ["CHECK_SHUTDOWN_LOGIC", "CHECK_LOG_SUPPRESSION", "COMPARE_RISK"],
    4: ["IDENTIFY_FIRMWARE", "CHECK_SHUTDOWN_EVENT", "MATCH_TIMESTAMP"],
    5: ["CHECK_EXIT_EVENT", "IDENTIFY_DESTINATION", "DEFINE_PROTOCOL"]
}

# Static responses for GhostID_41
# These should be rule-based and factual.
RESPONSES = {
    "CONFIRM_EVENT": "yes",
    "IDENTIFY_USER": "rishab_sen",
    "IDENTIFY_DIRECTORY": "/core",
    "IDENTIFY_TRANSFER_METHOD": "vpn",
    "CHECK_TIMELINE": "21:45",
    "DETECT_ANOMALY": "true",
    "IDENTIFY_EDITOR": "vim",
    "CHECK_SHUTDOWN_LOGIC": "safe",
    "CHECK_LOG_SUPPRESSION": "false",
    "COMPARE_RISK": "high",
    "IDENTIFY_FIRMWARE": "v4.2",
    "CHECK_SHUTDOWN_EVENT": "confirmed",
    "MATCH_TIMESTAMP": "matched",
    "CHECK_EXIT_EVENT": "logged",
    "IDENTIFY_DESTINATION": "external",
    "DEFINE_PROTOCOL": "tcp"
}

@router.post("/chat")
async def chat_ghost(req: ChatRequest, authorization: str = Header(None)):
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
    
    current_task = session.get("task", 1)
    
    # Parse Query
    # Format "QUERY TYPE: <content>"
    if not req.query.startswith("QUERY TYPE:"):
        log_chat(req.session_id, "INVALID", req.query, "ERROR_FORMAT")
        raise HTTPException(status_code=400, detail="Invalid format. Must start with 'QUERY TYPE:'")
    
    parts = req.query.split(":", 1)
    if len(parts) < 2:
        log_chat(req.session_id, "INVALID", req.query, "ERROR_FORMAT")
        raise HTTPException(status_code=400, detail="Invalid format")
        
    query_type_raw = parts[0].replace("QUERY TYPE", "").strip()
    # Actually the type is usually just the KEY like "IDENTIFY_USER"
    # Wait, "QUERY TYPE: IDENTIFY_USER" -> the type IS "IDENTIFY_USER"
    # But prompt says "QUERY TYPE: formats". 
    # Let's assume the user types "QUERY TYPE: IDENTIFY_USER" or "QUERY TYPE: IDENTIFY_USER <args>"?
    # Spec says "Accept only fixed QUERY TYPE: formats... e.g. QUERY TYPE: IDENTIFY_USER"
    # So we assume the text AFTER 'QUERY TYPE:' is the TYPE + potentially args?
    # Prompt example: "Task 1: CONFIRM_EVENT, ..."
    # Let's assume the user sends "QUERY TYPE: CONFIRM_EVENT"
    
    # We clean the part after colon
    content = parts[1].strip()
    # The content MIGHT be just the type, or Type + args.
    # For now, let's treat the first word as the TYPE.
    query_words = content.split(" ")
    q_type = query_words[0].strip()
    
    # Validation of allowed types for task
    allowed = ALLOWED_QUERIES.get(current_task, [])
    if q_type not in allowed:
        log_chat(req.session_id, q_type, req.query, "ERROR_NOT_ALLOWED")
        raise HTTPException(status_code=400, detail=f"Query type {q_type} not allowed for Task {current_task}")
    
    # Deterministic Response
    response = RESPONSES.get(q_type, "UNKNOWN")
    
    log_chat(req.session_id, q_type, req.query, response)
    
    return {"response": response}
