from sqlalchemy.orm import Session

from app.models import Education, Experience, User, UserSkill
from app.repositories import user_repo
from app.repositories.skill_repo import get_or_create_skills
from app.schemas.profile import (
    EducationIn, EducationOut, ExperienceIn, ExperienceOut, ProfileOut, ProfileUpdate, SkillOut,
)


def set_skills(db: Session, user: User, names: list[str], source: str = "manual") -> None:
    skills = get_or_create_skills(db, names)
    existing = {us.skill_id: us for us in user.skills}
    wanted_ids = {s.id for s in skills}
    for us in list(user.skills):
        if us.skill_id not in wanted_ids:
            user.skills.remove(us)
    for s in skills:
        if s.id not in existing:
            user.skills.append(UserSkill(skill_id=s.id, source=source))


def replace_education(user: User, items: list[EducationIn]) -> None:
    user.education.clear()
    user.education.extend(Education(**i.model_dump()) for i in items)


def replace_experience(user: User, items: list[ExperienceIn]) -> None:
    user.experience.clear()
    user.experience.extend(Experience(**i.model_dump()) for i in items)


def completion(user: User, has_resume: bool) -> int:
    p = user.profile
    checks = [
        bool(p and p.headline), bool(p and p.summary), bool(p and p.location),
        bool(p and p.desired_role), len(user.skills) > 0, len(user.education) > 0,
        len(user.experience) > 0, has_resume,
    ]
    return round(100 * sum(checks) / len(checks))


def to_out(db: Session, user: User) -> ProfileOut:
    p = user.profile
    has_resume = user_repo.latest_resume(db, user.id) is not None
    return ProfileOut(
        id=user.id, email=user.email, full_name=user.full_name,
        headline=p.headline, summary=p.summary, location=p.location, desired_role=p.desired_role,
        preferred_job_type=p.preferred_job_type, preferred_location=p.preferred_location,
        skills=[SkillOut(name=us.skill.name, source=us.source) for us in user.skills],
        education=[EducationOut.model_validate(e) for e in user.education],
        experience=[ExperienceOut.model_validate(e) for e in user.experience],
        completion=completion(user, has_resume), has_resume=has_resume,
    )


def update(db: Session, user: User, data: ProfileUpdate) -> ProfileOut:
    fields = data.model_dump(exclude_unset=True)
    if "full_name" in fields and fields["full_name"]:
        user.full_name = fields["full_name"].strip()
    for key in ("headline", "summary", "location", "desired_role", "preferred_job_type", "preferred_location"):
        if key in fields:
            setattr(user.profile, key, fields[key])
    if data.skills is not None:
        set_skills(db, user, data.skills)
    if data.education is not None:
        replace_education(user, data.education)
    if data.experience is not None:
        replace_experience(user, data.experience)
    db.commit()
    db.refresh(user)
    return to_out(db, user)
