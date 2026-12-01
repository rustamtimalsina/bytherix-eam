from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.permissions import Permission
from app.core.tenant_context import TenantContext, require_permission
from app.db.session import get_db
from app.db.models.audit import AuditLog
from app.services.dlp_service import DLPShieldService, DLPResult
from app.services.policy_service import PolicyService

router = APIRouter(prefix="/security/dlp", tags=["Enterprise Security & DLP Shield"])
policy_router = APIRouter(prefix="/security", tags=["Workspace Guardrail Policy"])


class DLPScanRequest(BaseModel):
    text: str = Field(min_length=1, max_length=10000, description="Payload to inspect for sensitive data")


class DLPStatsResponse(BaseModel):
    total_redaction_events: int
    shield_status: str
    active_detectors_count: int
    recent_categories: List[Dict[str, Any]]


@router.get("/rules", status_code=status.HTTP_200_OK)
def get_dlp_rules(
    context: TenantContext = Depends(require_permission(Permission.RAG_QUERY)),
):
    """
    List all active DLP Shield detectors and compliance policies (Section 12 & 15).
    """
    rules = DLPShieldService.get_supported_detectors()
    return {
        "shield_active": True,
        "engine_version": "1.4.0-bytherix",
        "rules_count": len(rules),
        "rules": rules,
    }


@router.post("/scan", response_model=DLPResult, status_code=status.HTTP_200_OK)
def scan_text_dlp(
    data: DLPScanRequest,
    context: TenantContext = Depends(require_permission(Permission.RAG_QUERY)),
):
    """
    Dry-run DLP scan to inspect and preview redactions on arbitrary text.
    """
    return DLPShieldService.scan_and_mask(data.text)


@router.get("/stats", response_model=DLPStatsResponse, status_code=status.HTTP_200_OK)
def get_dlp_stats(
    context: TenantContext = Depends(require_permission(Permission.RAG_QUERY)),
    db: Session = Depends(get_db)
):
    """
    Return organization-level DLP Shield redaction statistics and health metrics.
    """
    # Count audit logs where action contains dlp_redaction
    total_events = (
        db.query(func.count(AuditLog.id))
        .filter(
            AuditLog.organization_id == context.organization.id,
            AuditLog.action == "security.dlp_redaction"
        )
        .scalar()
        or 0
    )

    detectors = DLPShieldService.get_supported_detectors()

    return DLPStatsResponse(
        total_redaction_events=total_events,
        shield_status="ACTIVE_ENFORCING",
        active_detectors_count=len(detectors),
        recent_categories=[
            {"category": d["id"], "name": d["name"], "severity": d["severity"]}
            for d in detectors
        ]
    )


class CustomRegexTestIn(BaseModel):
    pattern: str = Field(min_length=1, max_length=500, description="Regex pattern string to test")
    sample_text: str = Field(min_length=1, max_length=10000, description="Sample text to test against")
    rule_name: Optional[str] = Field("CUSTOM_RULE", max_length=50, description="Identifier name for redacted token")


class CustomRegexTestOut(BaseModel):
    is_valid_regex: bool
    matches_count: int
    masked_text: str
    matched_segments: List[str]
    error_message: Optional[str] = None


@router.post("/test-regex", response_model=CustomRegexTestOut, status_code=status.HTTP_200_OK)
def test_custom_regex(
    data: CustomRegexTestIn,
    context: TenantContext = Depends(require_permission(Permission.RAG_QUERY)),
):
    """
    Safely compile and test custom enterprise DLP regex rules with live masking preview.
    Enforces strict pattern bounds and non-destructive execution.
    """
    return DLPShieldService.test_custom_regex(
        pattern_str=data.pattern,
        sample_text=data.sample_text,
        rule_name=data.rule_name or "CUSTOM_RULE"
    )


class CustomDLPRuleItem(BaseModel):
    id: Optional[str] = None
    name: str = Field(min_length=1, max_length=60)
    pattern: str = Field(min_length=1, max_length=500)
    enabled: bool = True


class WorkspacePolicyOut(BaseModel):
    id: str
    organization_id: str
    system_prompt_override: str
    citation_strictness: str
    min_similarity_threshold: float
    refusal_message: str
    blocked_topics: List[str]
    custom_dlp_rules: List[CustomDLPRuleItem]
    enforce_on_agents: bool
    updated_by: Optional[str] = None


class WorkspacePolicyUpdate(BaseModel):
    system_prompt_override: Optional[str] = Field(None, max_length=4000)
    citation_strictness: Optional[str] = Field(None, pattern="^(strict|balanced|creative)$")
    min_similarity_threshold: Optional[float] = Field(None, ge=0.0, le=0.95)
    refusal_message: Optional[str] = Field(None, max_length=1000)
    blocked_topics: Optional[List[str]] = None
    custom_dlp_rules: Optional[List[CustomDLPRuleItem]] = None
    enforce_on_agents: Optional[bool] = None


def _serialize_policy(policy) -> WorkspacePolicyOut:
    return WorkspacePolicyOut(
        id=policy.id,
        organization_id=policy.organization_id,
        system_prompt_override=policy.system_prompt_override or "",
        citation_strictness=policy.citation_strictness,
        min_similarity_threshold=policy.min_similarity_threshold,
        refusal_message=policy.refusal_message,
        blocked_topics=policy.blocked_topics or [],
        custom_dlp_rules=[CustomDLPRuleItem(**r) for r in (policy.custom_dlp_rules or [])],
        enforce_on_agents=policy.enforce_on_agents,
        updated_by=policy.updated_by,
    )


@policy_router.get("/policy", response_model=WorkspacePolicyOut, status_code=status.HTTP_200_OK)
def get_workspace_policy(
    context: TenantContext = Depends(require_permission(Permission.RAG_QUERY)),
    db: Session = Depends(get_db),
):
    """Retrieve active workspace prompt & guardrail policy."""
    policy = PolicyService.get_or_create_policy(db, context.organization.id)
    return _serialize_policy(policy)


@policy_router.put("/policy", response_model=WorkspacePolicyOut, status_code=status.HTTP_200_OK)
def update_workspace_policy(
    data: WorkspacePolicyUpdate,
    context: TenantContext = Depends(require_permission(Permission.ORG_UPDATE)),
    db: Session = Depends(get_db),
):
    """Update workspace prompt persona, citation strictness, blocked topics, and custom DLP regex rules."""
    try:
        policy = PolicyService.update_policy(
            db=db,
            organization_id=context.organization.id,
            actor_email=context.user.email if context.user else "admin@bytherix.com",
            actor_id=context.user.id if context.user else None,
            system_prompt_override=data.system_prompt_override,
            citation_strictness=data.citation_strictness,
            min_similarity_threshold=data.min_similarity_threshold,
            refusal_message=data.refusal_message,
            blocked_topics=data.blocked_topics,
            custom_dlp_rules=(
                [r.model_dump() for r in data.custom_dlp_rules]
                if data.custom_dlp_rules is not None
                else None
            ),
            enforce_on_agents=data.enforce_on_agents,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return _serialize_policy(policy)


@policy_router.post("/policy/reset", response_model=WorkspacePolicyOut, status_code=status.HTTP_200_OK)
def reset_workspace_policy(
    context: TenantContext = Depends(require_permission(Permission.ORG_UPDATE)),
    db: Session = Depends(get_db),
):
    """Reset workspace prompt and guardrail policy to enterprise defaults."""
    policy = PolicyService.reset_policy(
        db=db,
        organization_id=context.organization.id,
        actor_email=context.user.email if context.user else "admin@bytherix.com",
        actor_id=context.user.id if context.user else None,
    )
    return _serialize_policy(policy)

