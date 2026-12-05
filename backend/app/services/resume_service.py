import logging
import uuid
from pathlib import Path

from pypdf import PdfReader
from sqlalchemy.orm import Session

from app.ai import gemini
from app.ai.prompts import SKILL_EXTRACTION_SYSTEM
from app.ai.skills_taxonomy import find_skills, normalize_skill
from app.core.config import settings
from app.core.exceptions import NotFoundError, ValidationFailed
from app.models import Resume, User
from app.schemas.resume import ParsedResume, ResumeConfirm
from app.services import profile_service

logger = logging.getLogger("careerpilot.resume")


def extract_pdf_text(path: Path) -> str:
    try:
        reader = PdfReader(str(path))
        return "\n".join((page.extract_text() or "") for page in reader.pages).strip()
    except Exception as exc:
        raise ValidationFailed("We couldn't read this PDF. Make sure it's a valid, unprotected PDF.") from exc


def parse_resume_text(text: str) -> ParsedResume:
    """Rule-based explicit skills always; Gemini adds inferred skills, education and experience when configured."""
    explicit = set(find_skills(text))
    parsed = ParsedResume(explicit_skills=sorted(explicit))
    if not gemini.is_configured():
        return parsed
    try:
        data = gemini.generate_json(f"Resume text:\n\n{text[:12000]}", system=SKILL_EXTRACTION_SYSTEM)
        llm = ParsedResume.model_validate(
            {
                "explicit_skills": [normalize_skill(s) for s in data.get("explicit_skills", [])],
                "inferred_skills": [normalize_skill(s) for s in data.get("inferred_skills", [])],
                "education": [e for e in data.get("education", []) if e.get("institution")],
                "experience": [e for e in data.get("experience", []) if e.get("company") and e.get("title")],
            }
        )
        all_explicit = sorted(explicit | set(llm.explicit_skills))
        inferred = sorted(set(llm.inferred_skills) - set(all_explicit))
        return ParsedResume(
            explicit_skills=all_explicit, inferred_skills=inferred,
            education=llm.education, experience=llm.experience,
        )
    except Exception as exc:  # keep the rule-based result if the LLM step fails
        logger.warning("LLM resume parsing skipped: %s", exc)
        return parsed


async def save_upload(db: Session, user: User, file) -> Resume:
    if not (file.filename or "").lower().endswith(".pdf") or file.content_type not in ("application/pdf", "application/x-pdf"):
        raise ValidationFailed("Only PDF files are accepted.")
    content = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise ValidationFailed(f"File is too large. Maximum size is {settings.MAX_UPLOAD_MB} MB.")
    if not content.startswith(b"%PDF"):
        raise ValidationFailed("This file doesn't look like a real PDF.")

    upload_dir = Path(settings.UPLOAD_DIR) / str(user.id)
    upload_dir.mkdir(parents=True, exist_ok=True)
    path = upload_dir / f"{uuid.uuid4().hex}.pdf"  # never trust the client filename on disk
    path.write_bytes(content)

    text = extract_pdf_text(path)
    if len(text) < 30:
        path.unlink(missing_ok=True)
        raise ValidationFailed("No readable text found. Scanned/image-only PDFs aren't supported yet.")

    resume = Resume(
        user_id=user.id, filename=Path(file.filename).name[:255], stored_path=str(path),
        extracted_text=text, parsed_data=parse_resume_text(text).model_dump(), status="parsed",
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)
    return resume


def get_resume(db: Session, user: User, resume_id: int) -> Resume:
    resume = db.get(Resume, resume_id)
    if not resume or resume.user_id != user.id:
        raise NotFoundError("Resume not found.")
    return resume


def confirm(db: Session, user: User, resume_id: int, data: ResumeConfirm) -> Resume:
    resume = get_resume(db, user, resume_id)
    explicit = set(resume.parsed_data.get("explicit_skills", [])) if resume.parsed_data else set()
    profile_service.set_skills(db, user, data.skills)
    for us in user.skills:
        us.source = "explicit" if us.skill.name in explicit else "inferred"
    profile_service.replace_education(user, data.education)
    profile_service.replace_experience(user, data.experience)
    resume.parsed_data = ParsedResume(
        explicit_skills=sorted(explicit & set(data.skills)),
        inferred_skills=sorted(set(data.skills) - explicit),
        education=data.education, experience=data.experience,
    ).model_dump()
    resume.status = "confirmed"
    db.commit()
    db.refresh(resume)
    return resume
