from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.exceptions import NotFoundError
from app.database.session import get_db
from app.models import User
from app.repositories import user_repo
from app.schemas.resume import ResumeConfirm, ResumeOut
from app.services import resume_service

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("", response_model=ResumeOut, status_code=201)
async def upload_resume(file: UploadFile, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return await resume_service.save_upload(db, user, file)


@router.get("/latest", response_model=ResumeOut)
def latest(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resume = user_repo.latest_resume(db, user.id)
    if not resume:
        raise NotFoundError("No resume uploaded yet.")
    return resume


@router.get("/{resume_id}", response_model=ResumeOut)
def get_resume(resume_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return resume_service.get_resume(db, user, resume_id)


@router.put("/{resume_id}/confirm", response_model=ResumeOut)
def confirm_resume(resume_id: int, data: ResumeConfirm, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return resume_service.confirm(db, user, resume_id, data)
