import os
import secrets
from datetime import datetime, timedelta
import bcrypt
import jwt
from app.db import teams, sessions
from pymongo.errors import DuplicateKeyError

SECRET_KEY = os.getenv("SECRET_KEY", "insecure-change-me")
ALGORITHM = "HS256"

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode(), salt).decode()

def verify_password(password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed_password.encode())

def create_team(team_name: str, password: str):
    """
    Registers a new team. Returns team_id or raises ValueError provided duplicate.
    """
    hashed = hash_password(password)
    team_doc = {
        "team_name": team_name,
        "password_hash": hashed,
        "created_at": datetime.utcnow()
    }
    try:
        result = teams.insert_one(team_doc)
        return str(result.inserted_id)
    except DuplicateKeyError:
        raise ValueError("Team name already exists")

def authenticate_team(team_name: str, password: str):
    """
    Verifies credentials. Returns team document or None.
    """
    team = teams.find_one({"team_name": team_name})
    if not team:
        return None
    if verify_password(password, team["password_hash"]):
        return team
    return None

def create_access_token(data: dict, expires_delta: timedelta = timedelta(hours=24)):
    to_encode = data.copy()
    expire = datetime.utcnow() + expires_delta
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None
