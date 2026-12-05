from pydantic import BaseModel, ConfigDict, Field


class EducationIn(BaseModel):
    institution: str = Field(min_length=1, max_length=200)
    degree: str | None = None
    field_of_study: str | None = None
    start_year: int | None = None
    end_year: int | None = None


class EducationOut(EducationIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ExperienceIn(BaseModel):
    company: str = Field(min_length=1, max_length=200)
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None
    start_date: str | None = None
    end_date: str | None = None


class ExperienceOut(ExperienceIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    headline: str | None = None
    summary: str | None = None
    location: str | None = None
    desired_role: str | None = None
    preferred_job_type: str | None = None
    preferred_location: str | None = None
    skills: list[str] | None = None
    education: list[EducationIn] | None = None
    experience: list[ExperienceIn] | None = None


class SkillOut(BaseModel):
    name: str
    source: str


class ProfileOut(BaseModel):
    id: int
    email: str
    full_name: str
    headline: str | None = None
    summary: str | None = None
    location: str | None = None
    desired_role: str | None = None
    preferred_job_type: str | None = None
    preferred_location: str | None = None
    skills: list[SkillOut] = []
    education: list[EducationOut] = []
    experience: list[ExperienceOut] = []
    completion: int = 0
    has_resume: bool = False
