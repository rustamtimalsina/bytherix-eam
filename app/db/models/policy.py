from typing import Any, Dict, List, Optional
from sqlalchemy import Boolean, Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class WorkspacePolicy(Base):
    """
    Tenant-scoped AI Prompt & Guardrail Policy (Sections 8.2, 11 & 12).
    Controls custom system persona, citation strictness thresholds,
    blocked topics/keywords, and persistent custom DLP regex rules.
    """
    __tablename__ = "workspace_policies"

    organization_id: Mapped[str] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    system_prompt_override: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    citation_strictness: Mapped[str] = mapped_column(
        String(32), default="balanced", nullable=False
    )  # "strict" | "balanced" | "creative"
    min_similarity_threshold: Mapped[float] = mapped_column(
        Float, default=0.25, nullable=False
    )
    refusal_message: Mapped[str] = mapped_column(
        Text,
        default="I cannot answer this request under your organization's active grounding and compliance policy.",
        nullable=False,
    )
    blocked_topics: Mapped[List[str]] = mapped_column(JSON, default=list, nullable=False)
    # List of dicts: [{"id": str, "name": str, "pattern": str, "enabled": bool}]
    custom_dlp_rules: Mapped[List[Dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    enforce_on_agents: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    updated_by: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
