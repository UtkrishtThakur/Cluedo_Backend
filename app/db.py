import os
import sys
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")
DB_NAME = os.getenv("DB_NAME", "hackathon_game")

if not MONGO_URL:
    print("CRITICAL: MONGO_URL not set in environment.")
    sys.exit(1)

try:
    client = MongoClient(MONGO_URL, serverSelectionTimeoutMS=5000)
    # Fail fast check
    client.admin.command('ping')
    print("Connected to MongoDB successfully.")
except Exception as e:
    print(f"CRITICAL: Could not connect to MongoDB: {e}")
    sys.exit(1)

db = client[DB_NAME]

# Collections
teams = db.teams
sessions = db.sessions
submissions = db.submissions
chat_logs = db.chat_logs

# Ensure indexes
# Team name must be unique
teams.create_index("team_name", unique=True)
# Session lookups by team_id
sessions.create_index("team_id")
# Submissions by session
submissions.create_index("session_id")
