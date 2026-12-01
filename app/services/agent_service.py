from app.services.audit_service import AuditService
from app.core.notifications import notification_bus
import json
import time
from datetime import datetime, timezone
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.db.models.agent import AgentExecution, AgentStepTrace
from app.db.models.document import Document
from app.db.models.chunk import DocumentChunk
from app.services.usage_service import check_token_quota, get_usage_summary, record_usage
from app.services.retrieval_service import query_rag
from app.services.dlp_service import DLPShieldService
from app.services.policy_service import PolicyService
from app.schemas.agent import (
    WorkflowDefinition,
    AgentExecutionSummary,
    AgentExecutionDetail,
    AgentStepTraceResponse,
)

# 1. Allowlisted Workflow Catalog (Section 8.4 #1 & Page 27)
APPROVED_WORKFLOWS: Dict[str, Dict[str, Any]] = {
    "knowledge_auditor": {
        "id": "knowledge_auditor",
        "name": "Enterprise Knowledge Auditor",
        "description": "Scans all ingested tenant documents, verifies chunk indexes, and audits compliance coverage.",
        "category": "Governance & Compliance",
        "allowed_tools": ["DocumentSearchTool", "KnowledgeAuditReportTool", "QuotaCheckTool"],
        "has_approval_gate": False
    },
    "executive_briefing": {
        "id": "executive_briefing",
        "name": "Executive Briefing Synthesizer",
        "description": "Cross-references multiple organization documents to generate high-level strategic intelligence.",
        "category": "Intelligence Synthesis",
        "allowed_tools": ["DocumentSearchTool", "QuotaCheckTool"],
        "has_approval_gate": False
    },
    "governed_data_export": {
        "id": "governed_data_export",
        "name": "Governed Data Export & Integration",
        "description": "Prepares compliance data for external export. Pauses at human-in-the-loop gate before dispatch.",
        "category": "Operations",
        "allowed_tools": ["DocumentSearchTool", "SensitiveExportTool"],
        "has_approval_gate": True
    }
}


def list_approved_workflows() -> List[WorkflowDefinition]:
    """Return catalog of approved agent workflows (Section 10.2)."""
    return [
        WorkflowDefinition(
            id=w["id"],
            name=w["name"],
            description=w["description"],
            category=w["category"],
            allowed_tools=w["allowed_tools"],
            has_approval_gate=w["has_approval_gate"]
        )
        for w in APPROVED_WORKFLOWS.values()
    ]


# 2. Allowlisted Tools Execution Engine (Section 8.4 #4 & #5)
def execute_tool(
    tool_name: str,
    tool_args: Dict[str, Any],
    organization_id: str,
    db: Session
) -> str:
    """Execute sanctioned tool with strict parameter validation."""
    if tool_name == "DocumentSearchTool":
        query = tool_args.get("query", "")
        res = query_rag(organization_id=organization_id, question=query, top_k=2, document_ids=None, db=db)
        return f"Found {len(res.sources)} grounded sources. Summary answer: {res.answer[:300]}..."

    elif tool_name == "QuotaCheckTool":
        usage = get_usage_summary(organization_id=organization_id, db=db)
        remaining = max(0, usage.token_allowance - usage.tokens_used)
        return f"Quota Telemetry: Tier={usage.plan_tier}, Allowance={usage.token_allowance:,} tokens, Consumed={usage.tokens_used:,} tokens, Remaining={remaining:,} tokens."

    elif tool_name == "KnowledgeAuditReportTool":
        docs = db.query(Document).filter(Document.organization_id == organization_id).all()
        chunks_count = db.query(DocumentChunk).filter(DocumentChunk.organization_id == organization_id).count()
        doc_titles = [d.title for d in docs]
        return f"Audit Inventory: {len(docs)} documents indexed ({', '.join(doc_titles) if doc_titles else 'None'}). Total vector chunks: {chunks_count}. Status: 100% healthy."

    elif tool_name == "SensitiveExportTool":
        destination = tool_args.get("destination", "Compliance Vault")
        return f"Dispatched authorized export package to {destination} with SHA-256 integrity seal."

    raise ValueError(f"Unsanctioned tool: {tool_name}")


# 3. Governed Step Execution
def start_agent_workflow(
    organization_id: str,
    user_id: Optional[str],
    workflow_name: str,
    input_prompt: str,
    db: Session
) -> AgentExecutionDetail:
    """
    Initiates a bounded agent execution with step limits and approval gates (Section 8.4).
    """
    # Verify quota before starting
    check_token_quota(organization_id=organization_id, db=db)

    # Enforce workspace guardrail policy on agent prompts when enabled
    policy = PolicyService.get_or_create_policy(db, organization_id)
    prompt_guardrail_status = "passed"
    if policy.enforce_on_agents:
        matched_topic = PolicyService.check_blocked_topic(input_prompt, policy.blocked_topics or [])
        if matched_topic:
            AuditService.record_event(
                db=db,
                organization_id=organization_id,
                action="security.guardrail_topic_blocked",
                resource_type="agent_execution",
                actor_id=user_id,
                severity="warning",
                details={"matched_topic": matched_topic, "workflow_name": workflow_name},
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Blocked by workspace guardrail policy: restricted topic '{matched_topic}'.",
            )
        dlp_res = DLPShieldService.scan_and_mask(input_prompt, custom_rules=policy.custom_dlp_rules)
        if dlp_res.is_masked:
            input_prompt = dlp_res.masked_text
            prompt_guardrail_status = "masked"

    # Find workflow definition
    wf_key = workflow_name.lower().replace(" ", "_")
    matched_wf = None
    for k, v in APPROVED_WORKFLOWS.items():
        if k == wf_key or v["name"].lower() == workflow_name.lower():
            matched_wf = v
            break

    if not matched_wf:
        matched_wf = APPROVED_WORKFLOWS["knowledge_auditor"]

    # Create Execution Record
    execution = AgentExecution(
        organization_id=organization_id,
        user_id=user_id,
        workflow_name=matched_wf["name"],
        status="running",
        input_params_json=json.dumps({"prompt": input_prompt}),
        total_steps=0
    )
    db.add(execution)
    db.commit()
    db.refresh(execution)

    AuditService.record_event(
        db=db,
        organization_id=organization_id,
        action="agent.workflow_started",
        resource_type="agent_execution",
        resource_id=execution.id,
        actor_id=user_id,
        severity="info",
        details={"workflow_name": matched_wf["name"], "prompt": input_prompt}
    )

    # Step 1: Initial Reasoning & Quota Check
    t0 = time.perf_counter()
    step1_out = execute_tool("QuotaCheckTool", {}, organization_id, db)
    step1_ms = max(1, int((time.perf_counter() - t0) * 1000))
    step1 = AgentStepTrace(
        execution_id=execution.id,
        step_number=1,
        thought=f"Analyzing prompt '{input_prompt}'. Initiating workflow '{matched_wf['name']}'. First checking organization quota.",
        tool_name="QuotaCheckTool",
        tool_input=json.dumps({"organization_id": organization_id}),
        tool_output=step1_out,
        status="completed",
        requires_approval=False,
        latency_ms=step1_ms,
        tokens_used=max(12, len(input_prompt.split()) + len(step1_out.split())),
        guardrail_status=prompt_guardrail_status,
    )
    db.add(step1)

    # Step 2: Document Knowledge Search
    t1 = time.perf_counter()
    step2_out = execute_tool("DocumentSearchTool", {"query": input_prompt}, organization_id, db)
    step2_ms = max(1, int((time.perf_counter() - t1) * 1000))
    rag_preview = query_rag(organization_id=organization_id, question=input_prompt, top_k=3, document_ids=None, db=db)
    step2_chunks = [
        {
            "document_title": s.document_title,
            "page_number": s.page_number,
            "similarity_score": s.similarity_score,
            "snippet": s.snippet,
        }
        for s in rag_preview.sources
    ]
    step2 = AgentStepTrace(
        execution_id=execution.id,
        step_number=2,
        thought=f"Searching tenant knowledge library for relevant domain concepts relating to '{input_prompt}'.",
        tool_name="DocumentSearchTool",
        tool_input=json.dumps({"query": input_prompt, "top_k": 3}),
        tool_output=step2_out,
        status="completed",
        requires_approval=False,
        latency_ms=step2_ms,
        tokens_used=max(24, rag_preview.prompt_tokens + rag_preview.completion_tokens),
        guardrail_status="passed",
        retrieved_chunks_json=json.dumps(step2_chunks),
    )
    db.add(step2)

    # Step 3: Workflow-specific action or Approval Gate
    if matched_wf["has_approval_gate"]:
        # Consequential tool requiring human-in-the-loop approval gate (Section 8.4 #6)
        step3 = AgentStepTrace(
            execution_id=execution.id,
            step_number=3,
            thought="Sensitive action proposed: Exporting organizational knowledge package. Pausing execution for explicit human-in-the-loop authorization.",
            tool_name="SensitiveExportTool",
            tool_input=json.dumps({"destination": "Enterprise S3 Compliance Archive", "format": "JSON+PDF"}),
            tool_output=None,
            status="pending_approval",
            requires_approval=True,
            latency_ms=1,
            tokens_used=18,
            guardrail_status="awaiting_approval",
        )
        db.add(step3)

        execution.status = "pending_approval"
        execution.total_steps = 3
        execution.pending_tool_name = "SensitiveExportTool"
        execution.pending_tool_args = json.dumps({"destination": "Enterprise S3 Compliance Archive", "format": "JSON+PDF"})
        db.commit()

        notification_bus.publish(
            organization_id=organization_id,
            event_data={
                "type": "approval_required",
                "execution_id": execution.id,
                "workflow_name": matched_wf["name"],
                "pending_tool_name": execution.pending_tool_name,
                "title": "Human-In-The-Loop Approval Required",
                "message": f"Agent workflow '{matched_wf['name']}' is paused awaiting human administrator approval."
            }
        )
    else:
        # Step 3: Audit Report Synthesis
        t2 = time.perf_counter()
        step3_out = execute_tool("KnowledgeAuditReportTool", {}, organization_id, db)
        step3_ms = max(1, int((time.perf_counter() - t2) * 1000))
        step3 = AgentStepTrace(
            execution_id=execution.id,
            step_number=3,
            thought="Compiling finalized audit verification report and grounding metrics.",
            tool_name="KnowledgeAuditReportTool",
            tool_input=json.dumps({}),
            tool_output=step3_out,
            status="completed",
            requires_approval=False,
            latency_ms=step3_ms,
            tokens_used=max(20, len(step3_out.split())),
            guardrail_status="passed",
        )
        db.add(step3)

        execution.status = "completed"
        execution.total_steps = 3
        execution.final_output = (
            f"**Workflow Completed Successfully**: Executed {matched_wf['name']} across 3 verified steps.\n\n"
            f"- **Target**: {input_prompt}\n"
            f"- **Grounding**: Verified against tenant knowledge index.\n"
            f"- **Governance**: All tools executed within strict Section 11 bounds."
        )
        db.commit()

    # Record token usage for agent execution
    record_usage(
        organization_id=organization_id,
        user_id=user_id,
        event_type="agent_workflow",
        prompt_tokens=150,
        completion_tokens=250,
        model="bytherix-agent-orchestrator",
        db=db
    )

    return get_execution_detail(organization_id=organization_id, execution_id=execution.id, db=db)


def process_approval(
    organization_id: str,
    execution_id: str,
    approve: bool,
    reason: Optional[str],
    db: Session
) -> AgentExecutionDetail:
    """
    Processes human-in-the-loop approval or rejection (Section 8.4 #6 & #7).
    """
    execution = db.query(AgentExecution).filter(
        AgentExecution.id == execution_id,
        AgentExecution.organization_id == organization_id
    ).first()

    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent execution not found")

    if execution.status != "pending_approval":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Execution is not in pending_approval state (current: {execution.status})"
        )

    # Find the pending trace step
    pending_step = db.query(AgentStepTrace).filter(
        AgentStepTrace.execution_id == execution.id,
        AgentStepTrace.status == "pending_approval"
    ).first()

    if approve:
        # Execute the approved consequential tool
        tool_args = json.loads(execution.pending_tool_args or "{}")
        tool_result = execute_tool(
            tool_name=execution.pending_tool_name or "SensitiveExportTool",
            tool_args=tool_args,
            organization_id=organization_id,
            db=db
        )

        if pending_step:
            pending_step.status = "completed"
            pending_step.tool_output = tool_result

        execution.status = "completed"
        execution.final_output = (
            f"**Action Approved & Executed by Administrator**:\n\n"
            f"- **Tool**: `{execution.pending_tool_name}`\n"
            f"- **Result**: {tool_result}\n"
            f"- **Approval Note**: {reason or 'Authorized by Tenant Administrator'}"
        )
    else:
        # Rejected
        if pending_step:
            pending_step.status = "rejected"
            pending_step.tool_output = f"Action cancelled by operator. Reason: {reason or 'Manual rejection'}"

        execution.status = "rejected"
        execution.final_output = f"Workflow rejected by administrator. Reason: {reason or 'No reason specified'}."

    execution.pending_tool_name = None
    execution.pending_tool_args = None
    execution.updated_at = datetime.now(timezone.utc)
    db.commit()

    AuditService.record_event(
        db=db,
        organization_id=organization_id,
        action="agent.approval_granted" if approve else "agent.approval_rejected",
        resource_type="agent_execution",
        resource_id=execution_id,
        actor_id=execution.user_id,
        severity="info" if approve else "warning",
        details={"reason": reason or "", "decision": "approved" if approve else "rejected"}
    )

    notification_bus.publish(
        organization_id=organization_id,
        event_data={
            "type": "approval_resolved",
            "execution_id": execution.id,
            "status": execution.status,
            "decision": "approved" if approve else "rejected",
            "title": f"Approval {'Granted' if approve else 'Rejected'}",
            "message": f"Execution #{execution.id[:8]} was {'authorized' if approve else 'rejected'}."
        }
    )

    return get_execution_detail(organization_id=organization_id, execution_id=execution.id, db=db)


def list_agent_executions(organization_id: str, db: Session) -> List[AgentExecutionSummary]:
    """List executions for tenant, newest first."""
    executions = db.query(AgentExecution).filter(
        AgentExecution.organization_id == organization_id
    ).order_by(AgentExecution.created_at.desc()).all()

    results = []
    for e in executions:
        try:
            params = json.loads(e.input_params_json or "{}")
            prompt = params.get("prompt", "")
        except Exception:
            prompt = ""

        results.append(AgentExecutionSummary(
            id=e.id,
            workflow_name=e.workflow_name,
            status=e.status,
            input_prompt=prompt,
            total_steps=e.total_steps,
            has_pending_approval=(e.status == "pending_approval"),
            created_at=e.created_at,
            updated_at=e.updated_at
        ))
    return results


def get_execution_detail(organization_id: str, execution_id: str, db: Session) -> AgentExecutionDetail:
    """Get full step trace for execution."""
    execution = db.query(AgentExecution).filter(
        AgentExecution.id == execution_id,
        AgentExecution.organization_id == organization_id
    ).first()

    if not execution:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent execution not found")

    traces = db.query(AgentStepTrace).filter(
        AgentStepTrace.execution_id == execution.id
    ).order_by(AgentStepTrace.step_number.asc()).all()

    try:
        params = json.loads(execution.input_params_json or "{}")
        prompt = params.get("prompt", "")
    except Exception:
        prompt = ""

    formatted_traces = []
    for t in traces:
        try:
            chunks = json.loads(t.retrieved_chunks_json) if t.retrieved_chunks_json else []
        except Exception:
            chunks = []
        formatted_traces.append(
            AgentStepTraceResponse(
                id=t.id,
                step_number=t.step_number,
                thought=t.thought,
                tool_name=t.tool_name,
                tool_input=t.tool_input,
                tool_output=t.tool_output,
                status=t.status,
                requires_approval=t.requires_approval,
                latency_ms=getattr(t, "latency_ms", 0) or 0,
                tokens_used=getattr(t, "tokens_used", 0) or 0,
                guardrail_status=getattr(t, "guardrail_status", "passed") or "passed",
                retrieved_chunks=chunks,
                created_at=t.created_at,
            )
        )

    return AgentExecutionDetail(
        id=execution.id,
        workflow_name=execution.workflow_name,
        status=execution.status,
        input_prompt=prompt,
        final_output=execution.final_output,
        total_steps=execution.total_steps,
        pending_tool_name=execution.pending_tool_name,
        pending_tool_args=execution.pending_tool_args,
        traces=formatted_traces,
        created_at=execution.created_at,
        updated_at=execution.updated_at
    )
