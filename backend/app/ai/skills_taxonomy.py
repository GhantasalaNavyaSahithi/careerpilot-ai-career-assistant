"""Rule-based skill detection. Works without any LLM and gives only *explicit* skills."""
import re

SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "sql", "html", "css",
    "react", "angular", "vue", "node.js", "express", "django", "flask", "fastapi", "spring boot",
    "postgresql", "mysql", "mongodb", "redis", "sqlalchemy", "docker", "kubernetes", "aws", "azure",
    "gcp", "git", "github actions", "ci/cd", "linux", "rest api", "graphql", "tailwind css",
    "machine learning", "deep learning", "nlp", "pandas", "numpy", "scikit-learn", "tensorflow",
    "pytorch", "data analysis", "power bi", "tableau", "excel", "figma", "ui/ux", "agile", "scrum",
    "communication", "leadership", "problem solving", "teamwork", "pytest", "selenium", "devops",
    "cybersecurity", "cloud computing", "data structures", "algorithms", "embedded systems",
]


def _pattern(skill: str) -> re.Pattern:
    return re.compile(r"(?<![\w+#.])" + re.escape(skill) + r"(?![\w+#])", re.IGNORECASE)


_PATTERNS = {s: _pattern(s) for s in SKILLS}


def find_skills(text: str) -> list[str]:
    return sorted(s for s, p in _PATTERNS.items() if p.search(text or ""))


def normalize_skill(name: str) -> str:
    return re.sub(r"\s+", " ", name.strip().lower())
