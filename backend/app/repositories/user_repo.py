from sqlalchemy.orm import Session

from app.models import Resume, User, UserProfile


def get_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email.lower()).first()


def get_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def create(db: Session, email: str, hashed_password: str, full_name: str) -> User:
    user = User(email=email.lower(), hashed_password=hashed_password, full_name=full_name)
    user.profile = UserProfile()
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def latest_resume(db: Session, user_id: int) -> Resume | None:
    return db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.id.desc()).first()
