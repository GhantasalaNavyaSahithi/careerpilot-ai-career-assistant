"""Career assistant agent with validated tool calling.

The model asks for a tool via JSON. Arguments are validated with Pydantic, and user-specific tools
always run for the *authenticated* user (the model can never choose another user_id)."""
import json
import logging

from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from app.ai import gemini
from app.ai.prompts import ASSISTANT_SYSTEM
from app.models import User

logger = logging.getLogger("careerpilot.agent")
MAX_STEPS = 4


class SearchJobsArgs(BaseModel):
    query: str = Field(min_length=1, max_length=200)
    location: str | None = None
    limit: int = Field(default=5, ge=1, le=10)


class NoArgs(BaseModel):
    pass


class ExplainArgs(BaseModel):
    job_id: int


def _search_jobs(db: Session, user: User, args: SearchJobsArgs):
    from app.services import job_service

    res = job_service.search(db, user, q=args.query, location=args.location, limit=args.limit)
    return [{"id": j.id, "title": j.title, "company": j.company, "location": j.location, "skills": j.skills} for j in res.items]


def _get_user_profile(db: Session, user: User, _: NoArgs):
    from app.services import profile_service

    p = profile_service.to_out(db, user)
    # minimal data only: no email, no raw resume text
    return {
        "headline": p.headline, "desired_role": p.desired_role, "location": p.location,
        "skills": [s.name for s in p.skills],
        "education": [f"{e.degree or ''} {e.field_of_study or ''} @ {e.institution}".strip() for e in p.education],
        "experience": [f"{e.title} @ {e.company}" for e in p.experience],
    }


def _analyze_resume(db: Session, user: User, _: NoArgs):
    from app.repositories import user_repo

    resume = user_repo.latest_resume(db, user.id)
    if not resume:
        return {"error": "The user has not uploaded a resume yet."}
    return {"status": resume.status, "parsed": resume.parsed_data}


def _explain_job_match(db: Session, user: User, args: ExplainArgs):
    from app.services import recommendation_service

    r = recommendation_service.explain_one(db, user, args.job_id)
    return {"job": r.job.title, "company": r.job.company, "matched": r.matched_skills,
            "missing": r.missing_skills, "explanation": r.explanation}


TOOLS = {
    "search_jobs": (SearchJobsArgs, _search_jobs),
    "get_user_profile": (NoArgs, _get_user_profile),
    "analyze_resume": (NoArgs, _analyze_resume),
    "explain_job_match": (ExplainArgs, _explain_job_match),
}


def run_tool(db: Session, user: User, name: str, raw_args: dict):
    if name not in TOOLS:
        return {"error": f"Unknown tool '{name}'."}
    schema, fn = TOOLS[name]
    try:
        args = schema.model_validate(raw_args or {})
    except ValidationError as exc:
        return {"error": f"Invalid arguments: {exc.errors()[0]['msg']}"}
    try:
        return fn(db, user, args)
    except Exception as exc:
        logger.warning("Tool %s failed: %s", name, exc)
        return {"error": str(exc)[:200]}


def answer(db: Session, user: User, history: list[tuple[str, str]], message: str) -> str:
    convo = "\n".join(f"{role}: {text}" for role, text in history[-10:])
    transcript = f"Conversation so far:\n{convo}\n\nuser: {message}"
    for _ in range(MAX_STEPS):
        raw = gemini.generate_text(transcript, system=ASSISTANT_SYSTEM)
        try:
            data = gemini.parse_json(raw)
        except json.JSONDecodeError:
            return raw.strip() or "Sorry, I couldn't produce an answer."
        if "answer" in data:
            return str(data["answer"])
        if "tool" in data:
            result = run_tool(db, user, data["tool"], data.get("args", {}))
            transcript += f"\n\nassistant: {json.dumps(data)}\ntool_result: {json.dumps(result, default=str)[:4000]}"
            continue
        return raw.strip()
    return "I couldn't finish that request. Could you try asking in a simpler way?"
