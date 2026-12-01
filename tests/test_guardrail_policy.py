import io
from fastapi.testclient import TestClient


def _signup_org(client: TestClient, suffix: str):
    resp = client.post(
        "/api/v1/auth/signup",
        json={
            "email": f"policy_{suffix}@bytherix.com",
            "password": "Password123!",
            "full_name": f"Policy Admin {suffix}",
            "organization_name": f"Policy Corp {suffix}",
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


def test_workspace_policy_crud_topic_blocking_and_custom_dlp(client: TestClient):
    org_a = _signup_org(client, "alpha")

    # 1. Default policy auto-provisions
    get_res = client.get("/api/v1/security/policy", headers=org_a["headers"])
    assert get_res.status_code == 200, get_res.text
    assert get_res.json()["citation_strictness"] == "balanced"
    assert get_res.json()["enforce_on_agents"] is True

    # 2. Save blocked topic + persistent custom regex rule (Nepal Citizenship)
    put_res = client.put(
        "/api/v1/security/policy",
        headers=org_a["headers"],
        json={
            "system_prompt_override": "Respond strictly in concise executive bullet points.",
            "citation_strictness": "strict",
            "min_similarity_threshold": 0.45,
            "blocked_topics": ["Project Titan", "acquisition"],
            "custom_dlp_rules": [
                {
                    "name": "NEPAL_CITIZENSHIP",
                    "pattern": r"\b\d{2}-\d{2}-\d{2}-\d{5}\b",
                    "enabled": True,
                }
            ],
            "enforce_on_agents": True,
        },
    )
    assert put_res.status_code == 200, put_res.text
    updated = put_res.json()
    assert updated["citation_strictness"] == "strict"
    assert updated["min_similarity_threshold"] == 0.45
    assert "Project Titan" in updated["blocked_topics"]
    assert len(updated["custom_dlp_rules"]) == 1

    # 3. Chat query matching a blocked topic is rejected with HTTP 403
    blocked_chat = client.post(
        "/api/v1/chat",
        headers=org_a["headers"],
        json={"question": "Tell me about Project Titan timelines."},
    )
    assert blocked_chat.status_code == 403
    assert "Project Titan" in blocked_chat.text

    # 4. Streaming chat matching a blocked topic is also rejected with HTTP 403
    blocked_stream = client.post(
        "/api/v1/chat/stream",
        headers=org_a["headers"],
        json={"question": "What is the acquisition status?"},
    )
    assert blocked_stream.status_code == 403
    assert "acquisition" in blocked_stream.text

    # 5. Chat query containing custom DLP pattern is masked automatically
    dlp_chat = client.post(
        "/api/v1/chat",
        headers=org_a["headers"],
        json={"question": "Verify citizen ID 27-01-79-12345 for onboarding."},
    )
    assert dlp_chat.status_code == 200, dlp_chat.text
    dlp_info = dlp_chat.json()["dlp_shield"]
    assert dlp_info["is_masked"] is True
    assert "NEPAL_CITIZENSHIP" in dlp_info["categories"]

    # 6. Reset policy restores defaults
    reset_res = client.post("/api/v1/security/policy/reset", headers=org_a["headers"])
    assert reset_res.status_code == 200, reset_res.text
    reset_data = reset_res.json()
    assert reset_data["citation_strictness"] == "balanced"
    assert reset_data["blocked_topics"] == []
    assert reset_data["custom_dlp_rules"] == []


def test_workspace_policy_strict_grounding_refusal(client: TestClient):
    org = _signup_org(client, "strict")

    # Build a real 1-page PDF with text so chunks are indexed
    from reportlab.pdfgen import canvas
    pdf_buf = io.BytesIO()
    c = canvas.Canvas(pdf_buf)
    c.drawString(72, 720, "Bytherix Q4 engineering architecture overview and deployment guide.")
    c.save()
    pdf_buf.seek(0)

    up = client.post(
        "/api/v1/documents",
        headers=org["headers"],
        files={"file": ("Policy_Test.pdf", pdf_buf, "application/pdf")},
        data={"title": "Policy Test Document"},
    )
    assert up.status_code == 201, up.text

    # Set strict mode with an unreachably high similarity threshold (0.95)
    custom_refusal = "Refused by strict enterprise grounding policy."
    put_res = client.put(
        "/api/v1/security/policy",
        headers=org["headers"],
        json={
            "citation_strictness": "strict",
            "min_similarity_threshold": 0.95,
            "refusal_message": custom_refusal,
        },
    )
    assert put_res.status_code == 200, put_res.text

    chat_res = client.post(
        "/api/v1/chat",
        headers=org["headers"],
        json={"question": "Summarize the revenue projections for Q4."},
    )
    assert chat_res.status_code == 200, chat_res.text
    body = chat_res.json()
    assert body["answer"] == custom_refusal
    assert body["sources"] == []


def test_workspace_policy_cross_tenant_isolation(client: TestClient):
    org_a = _signup_org(client, "iso_a")
    org_b = _signup_org(client, "iso_b")

    put_a = client.put(
        "/api/v1/security/policy",
        headers=org_a["headers"],
        json={"blocked_topics": ["top_secret_codename"]},
    )
    assert put_a.status_code == 200

    # Org B is unaffected by Org A's policy
    res_b = client.get("/api/v1/security/policy", headers=org_b["headers"])
    assert res_b.status_code == 200
    assert res_b.json()["blocked_topics"] == []
