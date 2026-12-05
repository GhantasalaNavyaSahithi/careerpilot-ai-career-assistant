from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.job import JobCreate, JobList, JobOut
from app.services import job_service

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("", response_model=JobOut, status_code=201)
def create_job(data: JobCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return job_service.create(db, user, data)


@router.get("", response_model=JobList)
def search_jobs(
    q: str | None = None,
    location: str | None = None,
    job_type: str | None = None,
    skills: list[str] = Query(default=[]),
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return job_service.search(db, user, q, location, job_type, skills, limit, offset)


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return job_service.get(db, user, job_id)


@router.post("/{job_id}/save")
def save_job(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"saved": job_service.toggle_save(db, user, job_id)}
