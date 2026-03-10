# Manual Tests

You'll need `curl` and `jq` (optional, for pretty printing).

## 1. Register a Team

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"team_name": "TeamAlpha", "password": "securepassword"}'
```

## 2. Login

```bash
# Save the token from the response!
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"team_name": "TeamAlpha", "password": "securepassword"}'
```

Response example:
```json
{"access_token":"...","token_type":"bearer","session_id":"..."}
```

## 3. Check State

Replace `<SESSION_ID>` with the one from login.

```bash
curl http://localhost:8000/session/<SESSION_ID>/state
```

## 4. Chat (GhostID)

Replace `<TOKEN>` and `<SESSION_ID>`.

```bash
curl -X POST http://localhost:8000/chat \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "<SESSION_ID>", "query": "QUERY TYPE: CONFIRM_EVENT"}'
```

## 5. Submit Answer

Attempt a correct answer for Round 1 Task 1 (see `app/answers_round1.py`).

```bash
curl -X POST http://localhost:8000/submit \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "<SESSION_ID>",
    "round": 1, 
    "task": 1, 
    "query_type": "CONFIRM_EVENT", 
    "answer": "yes"
  }'
```

Check state again to see if score increased.
