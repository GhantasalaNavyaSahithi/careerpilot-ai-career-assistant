import logging

from sqlalchemy.orm import Session, selectinload

from app.ai import gemini, ranking
from app.ai.prompts import EXPLAIN_MATCH_SYSTEM
from app.core.exceptions import AppError, NotFoundError
from app.models import Job, JobRecommendation, JobSkill, User
from app.schemas.job import RecommendationOut
from app.services import job_service

logger = logging.getLogger("careerpilot.recs")
MAX_JOBS_EMBEDDED_PER_RUN = 25


def user_skill_set(user: User) -> set[str]:
    return {us.skill.name for us in user.skills}


def profile_text(user: User) -> str:
    p = user.profile
    parts = [p.headline or "", p.desired_role or "", p.summary or "", ", ".join(sorted(user_skill_set(user)))]
    parts += [f"{e.title} at {e.company}. {e.description or ''}" for e in user.experience]
    return "\n".join(x for x in parts if x).strip()


def explain(job: Job, matched: list[str], missing: list[str], use_llm: bool) -> str:
    fallback = ranking.template_explanation(job.title, matched, missing)
    if not use_llm:
        return fallback
    try:
        prompt = (
            f"Job: {job.title} at {job.company}\nRequired skills: {sorted(js.skill.name for js in job.skills)}\n"
            f"Matched skills: {matched}\nMissing skills: {missing}\nJob description: {job.description[:1500]}"
        )
        text = gemini.generate_json(prompt, system=EXPLAIN_MATCH_SYSTEM).get("explanation", "").strip()
        return text or fallback
    except AppError:
        return fallback


def generate(db: Session, user: User, limit: int = 10, with_llm_explanations: bool = False) -> list[RecommendationOut]:
    skills = user_skill_set(user)
    jobs = db.query(Job).options(selectinload(Job.skills).selectinload(JobSkill.skill)).all()
    if not jobs:
        return []

    user_vec = None
    if gemini.is_configured() and profile_text(user):
        try:
            user_vec = gemini.embed(profile_text(user))
            embedded = 0
            for job in jobs:  # lazily embed jobs that were added while AI was off
                if job.embedding is None and embedded < MAX_JOBS_EMBEDDED_PER_RUN:
                    job.embedding = gemini.embed(f"{job.title}\n{job.company}\n{job.description}")
                    embedded += 1
            db.flush()
        except AppError as exc:
            logger.warning("Semantic matching skipped: %s", exc.message)
            user_vec = None

    results = []
    for job in jobs:
        job_skills = {js.skill.name for js in job.skills}
        overlap, matched, missing = ranking.skill_overlap(skills, job_skills)
        semantic = ranking.cosine(user_vec, job.embedding) if user_vec is not None and job.embedding is not None else None
        score = ranking.combine(semantic, overlap)
        results.append((score, semantic, overlap, matched, missing, job))
    results.sort(key=lambda r: r[0], reverse=True)

    out = []
    for rank, (score, semantic, overlap, matched, missing, job) in enumerate(results[:limit]):
        text = explain(job, matched, missing, use_llm=with_llm_explanations and rank < 5)
        rec = db.query(JobRecommendation).filter_by(user_id=user.id, job_id=job.id).first() or JobRecommendation(
            user_id=user.id, job_id=job.id
        )
        rec.score, rec.semantic_score, rec.skill_score = score, semantic, overlap
        rec.matched_skills, rec.missing_skills, rec.explanation = matched, missing, text
        db.add(rec)
        out.append(RecommendationOut(
            job=job_service.to_out(job), score=score,
            semantic_score=None if semantic is None else round(semantic * 100, 1),
            skill_score=round(overlap * 100, 1), matched_skills=matched, missing_skills=missing, explanation=text,
        ))
    db.commit()
    return out


def explain_one(db: Session, user: User, job_id: int) -> RecommendationOut:
    job = db.query(Job).options(selectinload(Job.skills).selectinload(JobSkill.skill)).filter(Job.id == job_id).first()
    if not job:
        raise NotFoundError("Job not found.")
    overlap, matched, missing = ranking.skill_overlap(user_skill_set(user), {js.skill.name for js in job.skills})
    return RecommendationOut(
        job=job_service.to_out(job), score=ranking.combine(None, overlap), semantic_score=None,
        skill_score=round(overlap * 100, 1), matched_skills=matched, missing_skills=missing,
        explanation=explain(job, matched, missing, use_llm=gemini.is_configured()),
    )
