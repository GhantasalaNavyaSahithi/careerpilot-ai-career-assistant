from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    location: str | None = None
    job_type: str | None = None
    description: str = Field(min_length=10)
    skills: list[str] = []


class JobOut(BaseModel):
    id: int
    title: str
    company: str
    location: str | None = None
    job_type: str | None = None
    description: str
    skills: list[str] = []
    created_at: datetime | None = None
    saved: bool = False


class JobList(BaseModel):
    items: list[JobOut]
    total: int


class RecommendationOut(BaseModel):
    job: JobOut
    score: float
    semantic_score: float | None = None
    skill_score: float
    matched_skills: list[str]
    missing_skills: list[str]
    explanation: str
