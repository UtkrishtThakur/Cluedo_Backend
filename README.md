# Referee Backend

Minimal, auditable referee backend for the hackathon.

## Setup

1. **Environment Variables**:
   Copy `.env.example` to `.env` and fill in `MONGO_URL`.
   ```bash
   cp .env.example .env
   ```

2. **Run with Docker**:
   ```bash
   docker-compose up --build
   ```
   The API will be available at `http://localhost:8000`.

## Endpoints

### Auth
- `POST /auth/register`: Register a new team.
- `POST /auth/login`: Login and get a session token.

### Game State
- `GET /session/{session_id}/state`: Get current round, task, score.

### Gameplay
- `POST /submit`: Submit an answer.
  - Header: `Authorization: Bearer <token>`
  - Body: `{"session_id": "...", "round": 1, "task": 1, "query_type": "...", "answer": "..."}`
- `POST /chat`: Query GhostID_41.
  - Header: `Authorization: Bearer <token>`
  - Body: `{"session_id": "...", "query": "QUERY TYPE: ..."}`

## Static Data

- `app/answers_round1.py`: Answers for Round 1.
- `app/answers_round2.py`: Answers for Round 2.
- `app/hints.py`: Hints configuration.

**IMPORTANT**: You must populate these files with the actual secret values from the design docs before deploying.

## Testing

See `TESTS.md` for manual verification steps.
