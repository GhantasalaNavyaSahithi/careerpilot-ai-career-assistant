import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.ai import gemini
from app.api.routes import assistant, auth, jobs, recommendations, resumes, users
from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.middleware.request_log import RequestLogMiddleware

setup_logging(settings.DEBUG)
logger = logging.getLogger("careerpilot")


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting %s (%s). Gemini configured: %s", settings.APP_NAME, settings.ENVIRONMENT, gemini.is_configured())
    yield


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True,
    allow_methods=["*"], allow_headers=["*"],
)
app.add_middleware(RequestLogMiddleware)
register_exception_handlers(app)

for r in (auth, users, resumes, jobs, recommendations, assistant):
    app.include_router(r.router)


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok", "ai_configured": gemini.is_configured()}
