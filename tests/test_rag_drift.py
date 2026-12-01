import io
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

from app.db.models.rag_drift import RAGBenchmarkBaseline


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
            "email": f"ragdrift_{suffix}@bytherix.com",
            "password": "Password123!",
            "full_name": f"Drift Lead {suffix}",
            "organization_name": f"Drift Corp {suffix}",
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


def test_rag_drift_baseline_check_alert_and_isolation(client: TestClient, db):
    org_a = _signup_org(client, "alpha")
    org_b = _signup_org(client, "beta")

    # 1. Upload document to Org A
    up = client.post(
        "/api/v1/documents",
        headers=org_a["headers"],
        files={"file": ("Drift_Spec.pdf", _make_pdf("Bytherix RAG Triad grounding evaluation specification."), "application/pdf")},
        data={"title": "RAG Drift Spec"},
    )
    assert up.status_code == 201, up.text
    doc_id = up.json()["id"]

    # 2. Pin baseline
    pin_res = client.post(
        f"/api/v1/documents/{doc_id}/drift-baseline",
        headers=org_a["headers"],
        json={"drift_threshold": 0.05},
    )
    assert pin_res.status_code == 200, pin_res.text
    baseline = pin_res.json()
    assert baseline["status"] == "healthy"
    assert baseline["drift_delta"] == 0.0

    # 3. List baselines (Org A sees 1, Org B sees 0)
    list_a = client.get("/api/v1/documents/drift/baselines", headers=org_a["headers"])
    assert list_a.status_code == 200
    assert len(list_a.json()) == 1

    list_b = client.get("/api/v1/documents/drift/baselines", headers=org_b["headers"])
    assert list_b.status_code == 200
    assert len(list_b.json()) == 0

    # 4. Run clean drift check -> 0 alerts
    clean_chk = client.post("/api/v1/documents/drift/check", headers=org_a["headers"], json={})
    assert clean_chk.status_code == 200, clean_chk.text
    assert clean_chk.json()["checked_count"] == 1
    assert clean_chk.json()["alerts_triggered"] == 0

    # 5. Simulate regression by raising baseline score above current benchmark score
    row = db.query(RAGBenchmarkBaseline).filter(RAGBenchmarkBaseline.document_id == doc_id).first()
    assert row is not None
    row.baseline_composite_score = 0.99
    db.commit()

    drift_chk = client.post("/api/v1/documents/drift/check", headers=org_a["headers"], json={})
    assert drift_chk.status_code == 200, drift_chk.text
    drift_data = drift_chk.json()
    assert drift_data["alerts_triggered"] == 1
    assert drift_data["results"][0]["status"] == "drift_detected"
    assert drift_data["results"][0]["drift_delta"] <= -0.05
