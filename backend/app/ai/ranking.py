import math

SEMANTIC_WEIGHT = 0.6
SKILL_WEIGHT = 0.4


def cosine(a, b) -> float:
    if a is None or b is None or len(a) == 0 or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def skill_overlap(user_skills: set[str], job_skills: set[str]) -> tuple[float, list[str], list[str]]:
    """Return (overlap 0-1, matched, missing). Overlap = share of the job's skills the user has."""
    if not job_skills:
        return 0.0, [], []
    matched = sorted(user_skills & job_skills)
    missing = sorted(job_skills - user_skills)
    return len(matched) / len(job_skills), matched, missing


def combine(semantic: float | None, skill: float) -> float:
    """Final 0-100 score. Falls back to skill overlap alone when embeddings are unavailable."""
    if semantic is None:
        return round(skill * 100, 1)
    semantic = max(0.0, min(1.0, semantic))
    return round((SEMANTIC_WEIGHT * semantic + SKILL_WEIGHT * skill) * 100, 1)


def template_explanation(job_title: str, matched: list[str], missing: list[str]) -> str:
    """Deterministic explanation built only from real data (used when no LLM is available)."""
    if matched:
        text = f"You already have {len(matched)} of the skills this {job_title} role asks for: {', '.join(matched)}."
    else:
        text = f"None of your listed skills match this {job_title} role's requirements yet."
    if missing:
        text += f" Skills to build: {', '.join(missing)}."
    return text
