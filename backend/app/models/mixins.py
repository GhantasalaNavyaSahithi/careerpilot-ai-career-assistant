from datetime import datetime

from sqlalchemy import DateTime, JSON, func
from sqlalchemy.orm import Mapped, mapped_column
from pgvector.sqlalchemy import Vector

from app.core.config import settings

# pgvector on PostgreSQL, JSON fallback so tests can run on SQLite.
EmbeddingType = Vector(settings.EMBEDDING_DIM).with_variant(JSON(), "sqlite")


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
