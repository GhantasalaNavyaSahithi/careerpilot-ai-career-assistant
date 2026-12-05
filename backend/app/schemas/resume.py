from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.schemas.profile import EducationIn, ExperienceIn


class ParsedResume(BaseModel):
    explicit_skills: list[str] = []
    inferred_skills: list[str] = []
    education: list[EducationIn] = []
    experience: list[ExperienceIn] = []


class ResumeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    filename: str
    status: str
    parsed_data: ParsedResume | None = None
    created_at: datetime


class ResumeConfirm(BaseModel):
    """User-reviewed data. Saved to the profile and marks the resume as confirmed."""
    skills: list[str]
    education: list[EducationIn] = []
    experience: list[ExperienceIn] = []
