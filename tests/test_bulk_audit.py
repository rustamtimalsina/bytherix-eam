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


def _signup_org(client: TestClient, suffix: str):
    resp = client.post(
        "/api/v1/auth/signup",
        json={
            "email": f"bulkaudit_{suffix}@bytherix.com",
            "password": "Password123!",
            "full_name": f"Audit Lead {suffix}",
            "organization_name": f"Audit Corp {suffix}",
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()
    return {
        "org_id": data["organization_id"],
        "headers": {
            "Authorization": f"Bearer {data['access_token']}",
            "X-Organization-Id": data["organization_id"],
        },
    }


def test_bulk_audit_lifecycle_dlp_sweep_pdf_and_isolation(client: TestClient):
    org_a = _signup_org(client, "alpha")
    org_b = _signup_org(client, "beta")

    # 1. Empty workspace returns 400
    empty_res = client.post("/api/v1/documents/bulk-audit", headers=org_a["headers"])
    assert empty_res.status_code == 400

    # 2. Upload 2 documents to Org A (one clean, one containing PII/email)
    up1 = client.post(
        "/api/v1/documents",
        headers=org_a["headers"],
        files={"file": ("Architecture.pdf", _make_pdf("Bytherix EAM multi-tenant RAG architecture specification."), "application/pdf")},
        data={"title": "Architecture Spec"},
    )
    assert up1.status_code == 201, up1.text

    up2 = client.post(
        "/api/v1/documents",
        headers=org_a["headers"],
        files={"file": ("Contacts.pdf", _make_pdf("Escalation contact: security-lead@acme-corp.com for SOC-2 reviews."), "application/pdf")},
        data={"title": "Security Contacts"},
    )
    assert up2.status_code == 201, up2.text

    # 3. Run bulk audit on Org A
    audit_res = client.post("/api/v1/documents/bulk-audit", headers=org_a["headers"])
    assert audit_res.status_code == 200, audit_res.text
    report = audit_res.json()
    assert report["organization_id"] == org_a["org_id"]
    assert report["total_documents"] == 2
    assert report["total_chunks_scanned"] >= 2
    assert report["total_dlp_findings"] >= 1
    assert "SOC-2" in report["compliance_attestation"]
    assert report["audit_event_id"] is not None
    assert len(report["documents"]) == 2

    # 4. Export signed ReportLab PDF
    pdf_res = client.post("/api/v1/documents/bulk-audit/export", headers=org_a["headers"])
    assert pdf_res.status_code == 200, pdf_res.text
    assert pdf_res.headers["content-type"].startswith("application/pdf")
    assert pdf_res.content.startswith(b"%PDF-")

    # 5. Cross-tenant isolation: Org B still has 0 documents
    org_b_res = client.post("/api/v1/documents/bulk-audit", headers=org_b["headers"])
    assert org_b_res.status_code == 400
