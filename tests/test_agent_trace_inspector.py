import io
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas


def _make_pdf(text: str) -> io.BytesIO:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    c.drawString(72, 720, text)
    c.save()
    buf.seek(0)
    return buf


def test_agent_trace_inspector_telemetry_and_chunks(client: TestClient):
    resp = client.post(
        "/api/v1/auth/signup",
        json={
            "email": "trace_inspector@bytherix.com",
            "password": "Password123!",
            "full_name": "Trace Lead",
            "organization_name": "Trace Inspector Corp",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    headers = {
        "Authorization": f"Bearer {data['access_token']}",
        "X-Organization-Id": data["organization_id"],
    }

    # Upload a PDF with real text so DocumentSearchTool retrieves chunks
    up = client.post(
        "/api/v1/documents",
        headers=headers,
        files={"file": ("Governance.pdf", _make_pdf("Bytherix enterprise governance and SOC-2 compliance framework."), "application/pdf")},
        data={"title": "Enterprise Governance Spec"},
    )
    assert up.status_code == 201, up.text

    # 1. Run Knowledge Auditor with PII in prompt to verify DLP guardrail_status + retrieved chunks
    run_res = client.post(
        "/api/v1/agents/executions",
        headers=headers,
        json={
            "workflow_name": "knowledge_auditor",
            "input_prompt": "Audit governance compliance for contact admin@bytherix.com",
        },
    )
    assert run_res.status_code == 201, run_res.text
    detail = run_res.json()
    traces = detail["traces"]
    assert len(traces) == 3

    # Step 1: QuotaCheckTool with masked guardrail status
    assert traces[0]["latency_ms"] >= 1
    assert traces[0]["tokens_used"] > 0
    assert traces[0]["guardrail_status"] == "masked"

    # Step 2: DocumentSearchTool with retrieved_chunks populated
    assert traces[1]["tool_name"] == "DocumentSearchTool"
    assert traces[1]["latency_ms"] >= 1
    assert len(traces[1]["retrieved_chunks"]) >= 1
    assert traces[1]["retrieved_chunks"][0]["document_title"] == "Enterprise Governance Spec"

    # 2. Run approval-gated workflow to verify awaiting_approval guardrail status
    gate_res = client.post(
        "/api/v1/agents/executions",
        headers=headers,
        json={
            "workflow_name": "governed_data_export",
            "input_prompt": "Export quarterly governance audit package",
        },
    )
    assert gate_res.status_code == 201, gate_res.text
    gate_traces = gate_res.json()["traces"]
    assert gate_traces[2]["guardrail_status"] == "awaiting_approval"
