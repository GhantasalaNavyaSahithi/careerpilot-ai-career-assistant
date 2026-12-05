from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.assistant import ChatRequest, ChatResponse, MessageOut, SessionOut
from app.services import assistant_service

router = APIRouter(prefix="/api/assistant", tags=["assistant"])


@router.post("/chat", response_model=ChatResponse)
def chat(data: ChatRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return assistant_service.chat(db, user, data)


@router.get("/sessions", response_model=list[SessionOut])
def sessions(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return assistant_service.list_sessions(db, user)


@router.get("/sessions/{session_id}/messages", response_model=list[MessageOut])
def messages(session_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return assistant_service.get_messages(db, user, session_id)
