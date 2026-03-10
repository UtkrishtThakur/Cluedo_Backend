from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from typing import Optional, List
from app.auth import decode_token, teams
from app.state import get_session_state, update_score_atomic, log_submission
from app.validate import validate_submission
from app.db import sessions

router = APIRouter()

class SubmitRequest(BaseModel):
    session_id: str
    round: int
    task: int
    query_type: Optional[str] = "DEFAULT" # Default for single-answer tasks
    answer: str
    evidence: Optional[List[str]] = []

@router.post("/submit")
async def submit_answer(req: SubmitRequest, authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing token")
    
    token = authorization.split(" ")[1] if " " in authorization else authorization
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    # Verify session ownership
    session = get_session_state(req.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    if session["team_id"] != payload["team_id"]:
        raise HTTPException(status_code=403, detail="Session does not belong to team")
    
    # Check lock (Round/Task mismatch)
    current_round = session.get("round", 1)
    current_task = session.get("task", 1)
    
    if req.round != current_round or req.task != current_task:
        raise HTTPException(status_code=400, detail=f"Locked. Current is Round {current_round} Task {current_task}")
    
    # Validation
    is_correct, points, _ = validate_submission(req.round, req.task, req.query_type, req.answer)
    
    # Early submission bonus check (10% if timed... prompt says 'when a team submits before the task timer ends')
    # Use simple logic: if correct, apply bonus if applicable.
    # Assuming 'timer' is managed by client or start_time delta.
    # For now, simplistic implementation: flat points.
    
    final_points = 0
    if is_correct:
        final_points = points
        # Apply bonus logic here if we have task duration data.
        # Placeholder for bonus:
        # if (datetime.utcnow() - session['start_time']).seconds < TASK_LIMIT:
        #    final_points += int(points * 0.1)

        # Update state
        # If task is correct, advance task.
        # Check for round completion logic (e.g. if task == 5 for round 1)
        advance_round = False
        advance_task = True
        
        # Hardcoded logic for round transition based on prompt (Round 1 = 5 tasks)
        if req.round == 1 and req.task == 5:
            advance_round = True
            advance_task = False # Reset to task 1 handled by update_score_atomic logic
        elif req.round == 2 and req.task == 6:
            # End of game?
            pass

        update_score_atomic(req.session_id, final_points, advance_task=advance_task, advance_round=advance_round)
    
    # Log valid or invalid attempts
    log_submission(
        session_id=req.session_id,
        round_num=req.round,
        task_num=req.task,
        query_type=req.query_type,
        answer_raw=req.answer,
        answer_norm=req.answer.lower().strip(), # Simple norm for log
        correct=is_correct,
        points_awarded=final_points,
        evidence=req.evidence
    )
    
    # Refetch state
    new_state = get_session_state(req.session_id)
    new_state_clean = {
        "round": new_state["round"],
        "task": new_state["task"],
        "score": new_state["score"],
        "hints_used": new_state["hints_used"]
    }
    
    return {
        "correct": is_correct,
        "points_awarded": final_points,
        "new_state": new_state_clean
    }
