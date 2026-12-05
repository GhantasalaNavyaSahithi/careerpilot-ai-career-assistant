import json
import logging
import re
import time

from app.core.config import settings
from app.core.exceptions import AIUnavailableError

logger = logging.getLogger("careerpilot.ai")
_client = None


def is_configured() -> bool:
    return bool(settings.GEMINI_API_KEY)


def _get_client():
    global _client
    if not is_configured():
        raise AIUnavailableError("Gemini is not configured. Set GEMINI_API_KEY in backend/.env.")
    if _client is None:
        from google import genai  # imported lazily so the app starts without the key

        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client


def _with_retry(fn, attempts: int = 3):
    for i in range(attempts):
        try:
            return fn()
        except Exception as exc:  # SDK raises various errors, incl. 429 rate limits
            msg = str(exc).lower()
            retryable = "429" in msg or "rate" in msg or "quota" in msg or "503" in msg
            if retryable and i < attempts - 1:
                time.sleep(2 ** i)
                continue
            logger.error("Gemini call failed: %s", exc)
            raise AIUnavailableError("The AI service failed or is rate limited. Please try again shortly.") from exc


def generate_text(prompt: str, system: str | None = None) -> str:
    client = _get_client()
    config = {"system_instruction": system} if system else None
    resp = _with_retry(lambda: client.models.generate_content(model=settings.GEMINI_MODEL, contents=prompt, config=config))
    return resp.text or ""


def parse_json(text: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.MULTILINE).strip()
    return json.loads(cleaned)


def generate_json(prompt: str, system: str | None = None) -> dict:
    client = _get_client()
    config = {"response_mime_type": "application/json"}
    if system:
        config["system_instruction"] = system
    resp = _with_retry(lambda: client.models.generate_content(model=settings.GEMINI_MODEL, contents=prompt, config=config))
    try:
        return parse_json(resp.text or "")
    except json.JSONDecodeError as exc:
        logger.warning("Model returned invalid JSON")
        raise AIUnavailableError("The AI returned an unreadable response. Please try again.") from exc


def embed(text: str) -> list[float]:
    client = _get_client()
    resp = _with_retry(lambda: client.models.embed_content(model=settings.GEMINI_EMBEDDING_MODEL, contents=text[:8000]))
    return list(resp.embeddings[0].values)
