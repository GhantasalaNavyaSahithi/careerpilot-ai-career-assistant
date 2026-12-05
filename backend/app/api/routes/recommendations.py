from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.job import RecommendationOut
from app.services import recommendation_service

router = APIRouter(prefix="/api/recommendations", tags=["recommendations"])


@router.get("", response_model=list[RecommendationOut])
def recommendations(
    limit: int = Query(10, ge=1, le=25),
    ai_explanations: bool = False,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return recommendation_service.generate(db, user, limit, with_llm_explanations=ai_explanations)


@router.get("/{job_id}/explain", response_model=RecommendationOut)
def explain_match(job_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return recommendation_service.explain_one(db, user, job_id)
