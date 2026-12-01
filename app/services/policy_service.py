import re
import uuid
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.db.models.policy import WorkspacePolicy
from app.services.audit_service import AuditService

DEFAULT_SYSTEM_PROMPT = (
    "You are Bytherix Enterprise AI Assistant. Synthesize your answer in clear, professional, "
    "and understandable language with bold key points and bullet lists where appropriate. "
    "When the user asks for code (e.g. Python, cURL, JavaScript), provide complete, clean, "
    "production-ready code formatted inside markdown code blocks (e.g. ```python ... ```). "
    "Always cite retrieved documents as [Source: Document Name, Page X]."
)

DEFAULT_REFUSAL_MESSAGE = (
    "I cannot answer this request under your organization's active grounding and compliance policy."
)

STRICTNESS_THRESHOLDS = {
    "strict": 0.42,
    "balanced": 0.25,
    "creative": 0.10,
}


class PolicyService:
    """Service layer for tenant-scoped AI prompt & guardrail policies."""

    @staticmethod
    def get_or_create_policy(db: Session, organization_id: str) -> WorkspacePolicy:
        policy = (
            db.query(WorkspacePolicy)
            .filter(WorkspacePolicy.organization_id == organization_id)
            .first()
        )
        if not policy:
            policy = WorkspacePolicy(
                organization_id=organization_id,
                system_prompt_override=DEFAULT_SYSTEM_PROMPT,
                citation_strictness="balanced",
                min_similarity_threshold=0.25,
                refusal_message=DEFAULT_REFUSAL_MESSAGE,
                blocked_topics=[],
                custom_dlp_rules=[],
                enforce_on_agents=True,
            )
            db.add(policy)
            db.commit()
            db.refresh(policy)
        return policy

    @staticmethod
    def update_policy(
        db: Session,
        organization_id: str,
        actor_email: str,
        actor_id: Optional[str] = None,
        system_prompt_override: Optional[str] = None,
        citation_strictness: Optional[str] = None,
        min_similarity_threshold: Optional[float] = None,
        refusal_message: Optional[str] = None,
        blocked_topics: Optional[List[str]] = None,
        custom_dlp_rules: Optional[List[Dict[str, Any]]] = None,
        enforce_on_agents: Optional[bool] = None,
    ) -> WorkspacePolicy:
        policy = PolicyService.get_or_create_policy(db, organization_id)

        if system_prompt_override is not None:
            policy.system_prompt_override = system_prompt_override.strip() or DEFAULT_SYSTEM_PROMPT

        if citation_strictness is not None:
            mode = citation_strictness.lower().strip()
            if mode not in STRICTNESS_THRESHOLDS:
                raise ValueError("citation_strictness must be 'strict', 'balanced', or 'creative'")
            policy.citation_strictness = mode
            if min_similarity_threshold is None:
                policy.min_similarity_threshold = STRICTNESS_THRESHOLDS[mode]

        if min_similarity_threshold is not None:
            policy.min_similarity_threshold = max(0.0, min(0.95, float(min_similarity_threshold)))

        if refusal_message is not None and refusal_message.strip():
            policy.refusal_message = refusal_message.strip()

        if blocked_topics is not None:
            cleaned = []
            seen = set()
            for t in blocked_topics:
                val = str(t).strip()
                if val and val.lower() not in seen:
                    seen.add(val.lower())
                    cleaned.append(val)
            policy.blocked_topics = cleaned

        if custom_dlp_rules is not None:
            validated_rules = []
            for r in custom_dlp_rules:
                pat = str(r.get("pattern", "")).strip()
                if not pat:
                    continue
                try:
                    re.compile(pat)
                except re.error as exc:
                    raise ValueError(f"Invalid regex in rule '{r.get('name', 'CUSTOM')}': {exc}")

                clean_name = (
                    re.sub(r"[^A-Za-z0-9_]+", "_", str(r.get("name", "CUSTOM_RULE")))
                    .upper()
                    .strip("_")
                    or "CUSTOM_RULE"
                )
                validated_rules.append(
                    {
                        "id": r.get("id") or f"rule_{uuid.uuid4().hex[:8]}",
                        "name": clean_name,
                        "pattern": pat,
                        "enabled": bool(r.get("enabled", True)),
                    }
                )
            policy.custom_dlp_rules = validated_rules

        if enforce_on_agents is not None:
            policy.enforce_on_agents = bool(enforce_on_agents)

        policy.updated_by = actor_email
        db.commit()
        db.refresh(policy)

        AuditService.record_event(
            db=db,
            organization_id=organization_id,
            action="security.guardrail_policy_updated",
            resource_type="workspace_policy",
            resource_id=policy.id,
            actor_email=actor_email,
            actor_id=actor_id,
            severity="warning",
            details={
                "citation_strictness": policy.citation_strictness,
                "min_similarity_threshold": policy.min_similarity_threshold,
                "blocked_topics_count": len(policy.blocked_topics or []),
                "custom_dlp_rules_count": len(policy.custom_dlp_rules or []),
                "enforce_on_agents": policy.enforce_on_agents,
            },
        )
        return policy

    @staticmethod
    def reset_policy(
        db: Session,
        organization_id: str,
        actor_email: str,
        actor_id: Optional[str] = None,
    ) -> WorkspacePolicy:
        return PolicyService.update_policy(
            db=db,
            organization_id=organization_id,
            actor_email=actor_email,
            actor_id=actor_id,
            system_prompt_override=DEFAULT_SYSTEM_PROMPT,
            citation_strictness="balanced",
            min_similarity_threshold=0.25,
            refusal_message=DEFAULT_REFUSAL_MESSAGE,
            blocked_topics=[],
            custom_dlp_rules=[],
            enforce_on_agents=True,
        )

    @staticmethod
    def check_blocked_topic(text: str, blocked_topics: List[str]) -> Optional[str]:
        if not text or not blocked_topics:
            return None
        lowered = text.lower()
        for topic in blocked_topics:
            t = topic.strip().lower()
            if not t:
                continue
            pattern = re.compile(rf"(?<!\w){re.escape(t)}(?!\w)")
            if pattern.search(lowered):
                return topic
        return None
