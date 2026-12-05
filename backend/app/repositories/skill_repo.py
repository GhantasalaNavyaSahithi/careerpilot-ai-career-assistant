from sqlalchemy.orm import Session

from app.ai.skills_taxonomy import normalize_skill
from app.models import Skill


def get_or_create_skills(db: Session, names: list[str]) -> list[Skill]:
    cleaned = sorted({normalize_skill(n) for n in names if n and n.strip()})
    if not cleaned:
        return []
    existing = {s.name: s for s in db.query(Skill).filter(Skill.name.in_(cleaned)).all()}
    for name in cleaned:
        if name not in existing:
            skill = Skill(name=name)
            db.add(skill)
            existing[name] = skill
    db.flush()
    return [existing[n] for n in cleaned]
