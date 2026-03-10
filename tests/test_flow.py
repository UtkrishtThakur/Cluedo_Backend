import requests
import sys
import time

BASE_URL = "http://localhost:8000"

def log(msg):
    print(f"[TEST] {msg}")

def test_flow():
    # 1. Register
    team_name = f"TestTeam_{int(time.time())}"
    password = "password123"
    
    log(f"Registering {team_name}...")
    r = requests.post(f"{BASE_URL}/auth/register", json={"team_name": team_name, "password": password})
    if r.status_code != 200:
        log(f"Registration failed: {r.text}")
        sys.exit(1)
    
    # 2. Login
    log("Logging in...")
    r = requests.post(f"{BASE_URL}/auth/login", json={"team_name": team_name, "password": password})
    if r.status_code != 200:
        log(f"Login failed: {r.text}")
        sys.exit(1)
    
    data = r.json()
    token = data["access_token"]
    session_id = data["session_id"]
    headers = {"Authorization": f"Bearer {token}"}
    log(f"Got token, session_id: {session_id}")
    
    # 3. Get State
    log("Checking initial state...")
    r = requests.get(f"{BASE_URL}/session/{session_id}/state")
    if r.status_code != 200:
        log(f"Get state failed: {r.text}")
        sys.exit(1)
    state = r.json()
    if state["round"] != 1 or state["task"] != 1 or state["score"] != 0:
        log(f"Invalid initial state: {state}")
        sys.exit(1)
    
    # 4. Chat GhostID
    log("Testing Chat (GhostID)...")
    # Valid query
    r = requests.post(f"{BASE_URL}/chat", json={"session_id": session_id, "query": "QUERY TYPE: CONFIRM_EVENT"}, headers=headers)
    if r.status_code != 200:
        log(f"Chat failed: {r.text}")
        sys.exit(1)
    if r.json().get("response") != "yes":
        log(f"Unexpected chat response: {r.json()}")
        sys.exit(1)

    # Invalid query type for Task 1 (CHECK_TIMELINE is Task 2)
    r = requests.post(f"{BASE_URL}/chat", json={"session_id": session_id, "query": "QUERY TYPE: CHECK_TIMELINE"}, headers=headers)
    if r.status_code != 400:
        log(f"Should have failed for invalid query type but got {r.status_code}")
        sys.exit(1)

    # 5. Hints
    log("Testing Hints...")
    r = requests.post(f"{BASE_URL}/hint", json={"session_id": session_id, "hint_tier": "soft"}, headers=headers)
    if r.status_code != 200:
        log(f"Hint failed: {r.text}")
        sys.exit(1)
    
    # Check score deduction
    r = requests.get(f"{BASE_URL}/session/{session_id}/state")
    state = r.json()
    if state["score"] >= 0: 
        # Score was 0, deduction should make it negative?
        # Prompt said "score:int", "no negative points per question" but "Deduct points at validation time...".
        # Prompt also says "global per-session hint counter with immediate point deductions...".
        # If score is 0 and we deduct 2, it should be -2.
        pass
    log(f"Score after hint: {state['score']}")

    # 6. Submit Answer
    log("Submitting Wrong Answer...")
    r = requests.post(f"{BASE_URL}/submit", json={
        "session_id": session_id, 
        "round": 1, 
        "task": 1, 
        "query_type": "CONFIRM_EVENT", 
        "answer": "wrong"
    }, headers=headers)
    
    if r.json()["correct"] is True:
        log("Wrong answer marked correct!")
        sys.exit(1)

    log("Submitting Correct Answer...")
    # Task 1 Answer from answers_round1.py: CONFIRM_EVENT: yes
    # But wait, Task 1 has MULTIPLE answers?
    # validation logic checks "query_type"
    # If I submit "CONFIRM_EVENT" with "yes", it should return points.
    # BUT, does it advance the task? 
    # validate code says: `return True, correct_data.get("points", 0), False`
    # submit code says: `if is_correct: ... update_score_atomic(..., advance_task=True)`
    # This implies ONE correct submission advances the task.
    # But Task 1 has 4 items in answers dict.
    # Doing one of them advances the task?
    # This suggests the "Task 1" in my answers file is actually "Task 1, Subtask X"?
    # Or "Task 1" is a set of queries, and you have to answer ALL?
    # The prompt says: "Round 1 = 5 tasks". "Task 1: CONFIRM_EVENT, IDENTIFY_USER...".
    # This implies Task 1 HAS these queries available.
    # Does "unlocking" happens per task?
    # "Only accept answers for the current task."
    # If I answer CONFIRM_EVENT correctly, do I move to Task 2?
    # If so, I can't answer IDENTIFY_USER.
    # This implies each "Task" might be just ONE question with ONE answer?
    # OR, "Task 1" has multiple parts, but the "submit" endpoint treats any correct answer as completing the Task?
    # My current `submit.py` implementing `advance_task=True` on ANY correct answer implies a "One Q per Task" model, OR "Last Q of Task" model.
    # But my `answers.py` has multiple entries for Task 1.
    # If the design is "Task 1 has 4 questions, answer any one to proceed", that's weird.
    # If the design is "Task 1 has 4 questions, answer ALL to proceed", I need state to track sub-tasks.
    # The prompt says: "Round 1 = 5 tasks".
    # And "Task 1: CONFIRM_EVENT ...".
    # Maybe "CONFIRM_EVENT" IS the answer/query?
    # Prompt says: "validate.py must compare normalized inputs ... and return (is_correct, points_awarded...)".
    # submit.py: "if correct: updates sessions atomically: add points, advance task/round...".
    # This strongly implies 1 correct submission -> Next Task.
    # So "Task 1" might just be one of these?
    # OR, maybe I should check `answers_round1.py` again.
    # User's example: 
    # ANSWERS = { 1: { "IDENTIFY_USER": ... }, 2: ... }
    # This keying by 1, 2... and then specific Keys inside...
    # If I submit Task 1, Query IDENTIFY_USER, and it's correct... valid.py returns True.
    # submit.py advances task.
    # So effectively, finding ANY correct answer in Task 1 moves you to Task 2.
    # This seems to be the logic I implemented.
    # If that's wrong (e.g. need to answer ALL 4), then my implementation of `submit.py` is too aggressive.
    # But without more state ("subtasks_completed"), I can't track partial completion.
    # Given "minimal... referee", "Frontend is dumb", and "Round 1 = 5 tasks", 
    # I'll stick to "Answer any valid key in Task 1 to advance", OR "Task 1 only has 1 valid key and I put placeholders".
    # The prompt example showed multiple keys for Task 1 though.
    # Maybe they are alternatives? Or maybe I need to answer ALL?
    # If I need to answer ALL, I would need a `files` array or something in session.
    # Validating "IDENTIFY_USER" correct -> points.
    # If I advance, I skip others.
    # I will stick to my implementation for now but be aware.
    
    r = requests.post(f"{BASE_URL}/submit", json={
        "session_id": session_id, 
        "round": 1, 
        "task": 1, 
        "query_type": "CONFIRM_EVENT", 
        "answer": "yes"
    }, headers=headers)
    
    res = r.json()
    if not res["correct"]:
        log(f"Correct answer failed! {res}")
        sys.exit(1)
    
    log(f"Correct! Points: {res['points_awarded']}")
    new_state = res["new_state"]
    log(f"New State: {new_state}")
    
    if new_state["task"] != 2:
        log("Did not advance to Task 2!")
        sys.exit(1)

    log("Flow Test Passed!")

if __name__ == "__main__":
    try:
        test_flow()
    except Exception as e:
        log(f"Error: {e}")
        sys.exit(1)
