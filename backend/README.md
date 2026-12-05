# CareerPilot Backend (FastAPI)

REST API for CareerPilot: auth, profiles, resume parsing, jobs, recommendations and an AI career assistant.

## Stack
FastAPI, SQLAlchemy 2, Pydantic v2, PostgreSQL + pgvector, Alembic, JWT, Google Gemini.

## Setup
```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then edit values
```

### Database
```bash
# in psql as a superuser
CREATE USER careerpilot WITH PASSWORD 'change_me';
CREATE DATABASE careerpilot OWNER careerpilot;
\c careerpilot
CREATE EXTENSION IF NOT EXISTS vector;   # pgvector must be installed on your Postgres server
```
Set `DATABASE_URL` in `.env`, then:
```bash
alembic upgrade head
```

### Run
```bash
uvicorn app.main:app --reload --port 8000
```
Swagger docs: http://localhost:8000/docs  ·  Health: http://localhost:8000/api/health

### Tests
```bash
pytest
```
Tests use a temporary SQLite file, so no PostgreSQL is needed for them.

## Structure
```
app/
  main.py          app factory, CORS, routers
  core/            config, security (JWT/bcrypt), exceptions, logging
  api/routes/      auth, users, resumes, jobs, recommendations, assistant
  models/          SQLAlchemy models
  schemas/         Pydantic request/response models
  services/        business logic
  repositories/    small DB helpers
  ai/              Gemini client, prompts, ranking, skill taxonomy, agent (tool calling)
  middleware/      request logging
```

## How AI features behave
- **No `GEMINI_API_KEY`:** the app still works. Resume parsing finds *explicit* skills with a keyword taxonomy, and
  recommendations rank by skill overlap with template explanations built from real matched/missing skills.
  `/api/assistant/chat` returns **503** (no fake answers).
- **With a key:** Gemini adds inferred skills, education and experience extraction, embeddings (stored in pgvector columns),
  semantic + skill ranking (60% / 40%), and the tool-calling assistant (`search_jobs`, `get_user_profile`,
  `analyze_resume`, `explain_job_match`). Tool arguments are validated; user-specific tools always run as the signed-in user.

## TODO / known limits
- Scanned (image-only) PDFs need OCR.
- Semantic similarity is computed in Python for now; switch to a pgvector `<=>` SQL query when job volume grows (add an HNSW index).
- No rate limiting on API routes yet. Add one before public deployment.
