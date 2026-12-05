# Database

PostgreSQL 15+ with the `pgvector` extension. Schema is created by Alembic (`backend/alembic/versions`).

```sql
CREATE USER careerpilot WITH PASSWORD 'change_me';
CREATE DATABASE careerpilot OWNER careerpilot;
\c careerpilot
CREATE EXTENSION IF NOT EXISTS vector;
```
Then run `alembic upgrade head` from `backend/`.

Tables: users, user_profiles, education, experience, skills, user_skills, resumes, jobs, job_skills,
job_recommendations, saved_jobs, chat_sessions, chat_messages. `resumes.embedding` and `jobs.embedding` are `vector(768)`.
