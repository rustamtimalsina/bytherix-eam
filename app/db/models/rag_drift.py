from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class RAGBenchmarkBaseline(Base):
    """
    Stores pinned RAG Triad baseline scores per document for scheduled drift
    and regression alerting.
    """
    __tablename__ = "rag_benchmark_baselines"

    organization_id: Mapped[str] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    document_id: Mapped[str] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    baseline_composite_score: Mapped[float] = mapped_column(Float, nullable=False)
    baseline_groundedness: Mapped[float] = mapped_column(Float, nullable=False)
    baseline_grade: Mapped[str] = mapped_column(String(64), nullable=False)

    latest_composite_score: Mapped[float] = mapped_column(Float, nullable=False)
    latest_groundedness: Mapped[float] = mapped_column(Float, nullable=False)
    latest_grade: Mapped[str] = mapped_column(String(64), nullable=False)

    drift_threshold: Mapped[float] = mapped_column(Float, default=0.05, nullable=False)
    drift_delta: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status: Mapped[str] = mapped_column(
        String(32), default="healthy", nullable=False
    )  # "healthy" | "drift_detected"
    last_checked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    created_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
