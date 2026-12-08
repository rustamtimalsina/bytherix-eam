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
            "email": f"reindex_{suffix}@bytherix.com",
            "password": "Password123!",
            "full_name": f"Reindex Admin {suffix}",
            "organization_name": f"Reindex Corp {suffix}",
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


def test_document_reindex_version_bump_and_telemetry_circuit_breaker(client: TestClient):
    org_a = _signup_org(client, "alpha")
    org_b = _signup_org(client, "beta")

    # 1. Upload document (starts at version 1)
    up = client.post(
        "/api/v1/documents",
        headers=org_a["headers"],
        files={"file": ("Reindex_Spec.pdf", _make_pdf("Bytherix EAM document reindexing workflow."), "application/pdf")},
        data={"title": "Reindex Spec"},
    )
    assert up.status_code == 201, up.text
    doc = up.json()
    assert doc["version"] == 1
    doc_id = doc["id"]

    # 2. Re-index document -> version bumps to 2
    reindex_res = client.post(f"/api/v1/documents/{doc_id}/reindex", headers=org_a["headers"])
    assert reindex_res.status_code == 200, reindex_res.text
    reindexed = reindex_res.json()
    assert reindexed["version"] == 2
    assert reindexed["status"] == "ready"

    # 3. Cross-tenant isolation: Org B cannot reindex Org A's document
    iso_res = client.post(f"/api/v1/documents/{doc_id}/reindex", headers=org_b["headers"])
    assert iso_res.status_code == 404

    # 4. Telemetry includes circuit_breaker state
    tel_res = client.get("/api/v1/observability/telemetry", headers=org_a["headers"])
    assert tel_res.status_code == 200, tel_res.text
    tel = tel_res.json()
    assert "circuit_breaker" in tel
    assert str(tel["circuit_breaker"]["state"]).lower() in ("closed", "open", "half_open")
    assert "failure_count" in tel["circuit_breaker"]
