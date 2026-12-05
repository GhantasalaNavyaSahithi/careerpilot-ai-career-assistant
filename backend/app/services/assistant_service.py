from sqlalchemy.orm import Session

from app.ai import agent, gemini
from app.core.exceptions import AIUnavailableError, NotFoundError
from app.models import ChatMessage, ChatSession, User
from app.schemas.assistant import ChatRequest, ChatResponse, MessageOut


def chat(db: Session, user: User, data: ChatRequest) -> ChatResponse:
    if not gemini.is_configured():
        raise AIUnavailableError("The AI assistant isn't configured yet. Add GEMINI_API_KEY to backend/.env.")
    if data.session_id:
        session = db.get(ChatSession, data.session_id)
        if not session or session.user_id != user.id:
            raise NotFoundError("Chat session not found.")
    else:
        session = ChatSession(user_id=user.id, title=data.message[:60])
        db.add(session)
        db.flush()
    history = [(m.role, m.content) for m in session.messages]
    reply_text = agent.answer(db, user, history, data.message)
    db.add(ChatMessage(session_id=session.id, role="user", content=data.message))
    reply = ChatMessage(session_id=session.id, role="assistant", content=reply_text)
    db.add(reply)
    db.commit()
    db.refresh(reply)
    return ChatResponse(session_id=session.id, reply=MessageOut.model_validate(reply))


def list_sessions(db: Session, user: User):
    return db.query(ChatSession).filter_by(user_id=user.id).order_by(ChatSession.id.desc()).all()


def get_messages(db: Session, user: User, session_id: int):
    session = db.get(ChatSession, session_id)
    if not session or session.user_id != user.id:
        raise NotFoundError("Chat session not found.")
    return session.messages
