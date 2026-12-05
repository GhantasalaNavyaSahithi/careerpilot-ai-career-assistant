import logging

from sqlalchemy import or_
from sqlalchemy.orm import Session, selectinload

from app.ai import gemini
from app.ai.skills_taxonomy import find_skills
from app.core.exceptions import AppError, NotFoundError
from app.models import Job, JobSkill, SavedJob, User
from app.repositories.skill_repo import get_or_create_skills
from app.schemas.job import JobCreate, JobList, JobOut

logger = logging.getLogger("careerpilot.jobs")


def to_out(job: Job, saved: bool = False) -> JobOut:
    return JobOut(
        id=job.id, title=job.title, company=job.company, location=job.location, job_type=job.job_type,
        description=job.description, skills=sorted(js.skill.name for js in job.skills),
        created_at=job.created_at, saved=saved,
    )


def create(db: Session, user: User, data: JobCreate) -> JobOut:
    job = Job(
        title=data.title.strip(), company=data.company.strip(), location=data.location,
        job_type=data.job_type, description=data.description, created_by=user.id,
    )
    names = data.skills or find_skills(data.description)
    for skill in get_or_create_skills(db, names):
        job.skills.append(JobSkill(skill_id=skill.id))
    if gemini.is_configured():
        try:
            job.embedding = gemini.embed(f"{job.title}\n{job.company}\n{job.description}")
        except AppError as exc:
            logger.warning("Job embedding skipped: %s", exc.message)
    db.add(job)
    db.commit()
    db.refresh(job)
    return to_out(job)


def _base_query(db: Session):
    return db.query(Job).options(selectinload(Job.skills).selectinload(JobSkill.skill))


def search(
    db: Session, user: User, q: str | None = None, location: str | None = None,
    job_type: str | None = None, skills: list[str] | None = None, limit: int = 20, offset: int = 0,
) -> JobList:
    query = _base_query(db)
    if q:
        like = f"%{q.strip()}%"
        query = query.filter(or_(Job.title.ilike(like), Job.company.ilike(like), Job.description.ilike(like)))
    if location:
        query = query.filter(Job.location.ilike(f"%{location.strip()}%"))
    if job_type:
        query = query.filter(Job.job_type == job_type)
    for name in skills or []:
        query = query.filter(Job.skills.any(JobSkill.skill.has(name=name.strip().lower())))
    total = query.count()
    jobs = query.order_by(Job.id.desc()).offset(offset).limit(min(limit, 50)).all()
    saved_ids = {s.job_id for s in db.query(SavedJob).filter(SavedJob.user_id == user.id).all()}
    return JobList(items=[to_out(j, j.id in saved_ids) for j in jobs], total=total)


def get(db: Session, user: User, job_id: int) -> JobOut:
    job = _base_query(db).filter(Job.id == job_id).first()
    if not job:
        raise NotFoundError("Job not found.")
    saved = db.query(SavedJob).filter_by(user_id=user.id, job_id=job_id).first() is not None
    return to_out(job, saved)


def toggle_save(db: Session, user: User, job_id: int) -> bool:
    get(db, user, job_id)
    existing = db.query(SavedJob).filter_by(user_id=user.id, job_id=job_id).first()
    if existing:
        db.delete(existing)
        db.commit()
        return False
    db.add(SavedJob(user_id=user.id, job_id=job_id))
    db.commit()
    return True
