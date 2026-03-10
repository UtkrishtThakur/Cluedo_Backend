from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.auth import create_team, authenticate_team, create_access_token, decode_token, get_current_team_id
from app.state import create_session, get_session_state
from app.db import client
from pydantic import BaseModel
from datetime import datetime

# Import routers
from app.submit import router as submit_router
from app.chat import router as chat_router
from app.hints import router as hints_router

app = FastAPI(title="Hackathon Referee Backend", version="1.0.0")

# CORS (allow all for now, or restrict if needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup check
@app.on_event("startup")
async def startup_db_client():
    try:
        client.admin.command('ping')
        print("Connected to MongoDB")
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()

# Auth Models
class RegisterRequest(BaseModel):
    team_name: str
    password: str

class LoginRequest(BaseModel):
    team_name: str
    password: str

@app.post("/auth/register")
async def register(req: RegisterRequest):
    try:
        team_id = create_team(req.team_name, req.password)
        return {"team_id": team_id, "message": "Team registered successfully"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/auth/login")
async def login(req: LoginRequest):
    team = authenticate_team(req.team_name, req.password)
    if not team:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create session
    team_id = str(team["_id"])
    session_id = create_session(team_id)
    
    # Create token
    access_token = create_access_token({"sub": team["team_name"], "team_id": team_id})
    
    return {
        "access_token": access_token, 
        "token_type": "bearer", 
        "session_id": session_id
    }

@app.get("/session/{session_id}/state")
async def get_state(session_id: str):
    state = get_session_state(session_id)
    if not state:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Clean output
    return {
        "round": state["round"],
        "task": state["task"],
        "score": state["score"],
        "hints_used": state["hints_used"],
        "start_time": state["start_time"],
        "time_left": 3600 # Placeholder, implement real timer logic if needed
    }

# Include routers
app.include_router(submit_router)
app.include_router(chat_router)
app.include_router(hints_router)

# Utility endpoints
@app.get("/health")
async def health_check():
    return {"status": "ok", "timestamp": datetime.utcnow()}
