import os
import shutil
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)
from pypdf import PdfReader


def build_pdf():
    dest1 = r"C:\InternProject\bytherix-eam\Bytherix_EAM_Daily_Progress_Report_Dec1.pdf"
    dest2 = r"C:\Users\asus\OneDrive\Desktop\Bytherix_EAM_Daily_Progress_Report_Dec1.pdf"
    dest3 = r"C:\Users\asus\.gemini\antigravity\brain\2435dc4f-1042-437e-befd-903d974b9a53\Bytherix_EAM_Daily_Progress_Report_Dec1.pdf"

    doc = SimpleDocTemplate(
        dest1,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=26,
        bottomMargin=26,
    )

    styles = getSampleStyleSheet()
    COLOR_DARK = colors.HexColor("#0f172a")
    COLOR_PRIMARY = colors.HexColor("#1e293b")
    COLOR_TEXT = colors.HexColor("#334155")
    COLOR_MUTED = colors.HexColor("#475569")
    COLOR_BORDER = colors.HexColor("#cbd5e1")
    COLOR_BG_LIGHT = colors.HexColor("#f8fafc")
    COLOR_GREEN = colors.HexColor("#059669")
    COLOR_ACCENT = colors.HexColor("#2563eb")

    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=16.5,
        leading=20.0,
        textColor=COLOR_DARK,
        spaceAfter=3,
    )
    meta_style = ParagraphStyle(
        "DocMeta",
        fontName="Helvetica-Bold",
        fontSize=8.3,
        leading=11.0,
        textColor=COLOR_MUTED,
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "SectionH2",
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14.0,
        textColor=COLOR_DARK,
        spaceBefore=8.0,
        spaceAfter=3.5,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "BodyTextCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.2,
        leading=11.5,
        textColor=COLOR_TEXT,
        spaceAfter=4.0,
    )
    bullet_style = ParagraphStyle(
        "BulletCustom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.0,
        leading=11.2,
        textColor=COLOR_TEXT,
        leftIndent=8,
        spaceAfter=3.0,
    )
    table_header = ParagraphStyle(
        "TableHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10.0,
        textColor=colors.white,
    )
    table_cell = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.4,
        leading=9.8,
        textColor=COLOR_TEXT,
    )
    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.4,
        leading=9.8,
        textColor=COLOR_DARK,
    )
    table_status = ParagraphStyle(
        "TableStatus",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.4,
        leading=9.8,
        textColor=COLOR_GREEN,
    )

    story = [
        Paragraph("Bytherix EAM - Daily Progress Report", title_style),
        Paragraph(
            "Developer: Rustam Timalsina | Date: December 1, 2026 | Project: Bytherix EAM | "
            "Organization: Bytherix Technology Pvt. Ltd.",
            meta_style,
        ),
        HRFlowable(width="100%", thickness=1.2, color=COLOR_ACCENT, spaceAfter=8),

        # 1. What I Worked On Today
        Paragraph("1. What I Worked On Today", h2_style),
        Paragraph(
            "Today I completed a full-stack security and quota hardening pass across the platform and built "
            "four major enterprise AI governance features end-to-end (backend models, services, API routes, "
            "Next.js UI, and automated Pytest regression suites):",
            body_style,
        ),
    ]

    worked_items = [
        (
            "Security &amp; Quota Hardening (8c77608):",
            "Fixed APIKey column lookup (is_revoked, expires_at, user_id) in tenant_context.py; enforced "
            "plan-dynamic document limits via TIER_LIMITS in document_service.py and page.tsx; added JWT 'org' "
            "claim fallback in notifications.py and documents.py; enforced HMAC-SHA256 raw-body verification on "
            "Stripe webhooks; pseudonymized tenant_hash on Prometheus /metrics; and added UTF-8 encoding for "
            "Windows subprocess tests.",
        ),
        (
            "Interactive Prompt &amp; Guardrail Policy Editor (7ba9385):",
            "Created WorkspacePolicy model and PolicyService supporting custom system prompt overrides, "
            "citation strictness modes (strict / balanced / creative), blocked topics (HTTP 403 + audit event), "
            "and persistent custom DLP regex rules enforced across /chat, /chat/stream, and agent workflows. "
            "Added the Prompt &amp; Guardrail Policy tab inside DLPShieldModal.tsx.",
        ),
        (
            "Bulk Knowledge Base Audit &amp; SOC-2 PDF Export (1f47587):",
            "Implemented run_bulk_knowledge_audit() and build_bulk_audit_pdf() to sweep all active workspace "
            "documents across 5 RAG Triad probes and DLP scans in one pass, generating a signed ReportLab SOC-2 / "
            "ISO 27001 compliance PDF. Added POST /documents/bulk-audit, /bulk-audit/export, and BulkAuditModal.tsx.",
        ),
        (
            "Agent Workflow &amp; Tool-Call Trace Inspector (1fe2a8d):",
            "Enriched AgentStepTrace with latency_ms, tokens_used, guardrail_status (passed / masked / "
            "awaiting_approval), and retrieved_chunks_json. Added per-step telemetry pills and an expandable "
            "Inspect I/O &amp; Chunks drawer in the Agents tab.",
        ),
        (
            "Scheduled RAG Drift &amp; Regression Alerts (c489e3a):",
            "Built RAGBenchmarkBaseline and RAGDriftService to pin baseline scores, detect regressions against "
            "drift_threshold, and fire audit logs, SSE alerts, and rag.drift_detected webhooks. Added "
            "RAGDriftModal.tsx and a Pin Drift Baseline button inside RAGBenchmarkModal.tsx.",
        ),
    ]
    for title, desc in worked_items:
        story.append(Paragraph(f"&bull; <b>{title}</b> {desc}", bullet_style))

    # 2. Completed Tasks
    story.append(Paragraph("2. Completed Tasks", h2_style))
    task_rows = [
        [
            Paragraph("Task", table_header),
            Paragraph("Status", table_header),
            Paragraph("Details", table_header),
        ],
        [
            Paragraph("Security &amp; Quota Fixes", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("APIKey auth, plan-dynamic doc quotas, Stripe HMAC, JWT org fallback, metrics privacy, UTF-8 tests.", table_cell),
        ],
        [
            Paragraph("Prompt &amp; Guardrail Policy Editor", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("WorkspacePolicy DB, PolicyService, /security/policy endpoints, and DLPShieldModal Policy tab.", table_cell),
        ],
        [
            Paragraph("Bulk KB Audit &amp; SOC-2 PDF", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Workspace-wide RAG + DLP sweep, ReportLab SOC-2 PDF export, and BulkAuditModal.", table_cell),
        ],
        [
            Paragraph("Agent Trace Inspector", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Per-step latency, token cost, guardrail status, and expandable Inspect I/O &amp; Chunks drawer.", table_cell),
        ],
        [
            Paragraph("Scheduled RAG Drift Alerts", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Baseline pinning, regression threshold checks, SSE/webhook alerts, and RAGDriftModal.", table_cell),
        ],
        [
            Paragraph("TypeScript Typecheck", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Ran npx tsc --noEmit across entire frontend codebase: 0 compilation errors.", table_cell),
        ],
        [
            Paragraph("Backend Pytest Execution", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Added 4 new test suites and ran full suite: 92/92 passed (100% pass rate).", table_cell),
        ],
        [
            Paragraph("Git Commits &amp; Sync", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Committed 5 clean feature/fix commits on main; pushed 8c77608..1fe2a8d to GitHub.", table_cell),
        ],
    ]
    task_tbl = Table(task_rows, colWidths=[140, 65, 318], repeatRows=1)
    task_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_LIGHT]),
                ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(task_tbl)

    # 3. Issues I Ran Into & How I Fixed Them
    story.append(Paragraph("3. Issues I Ran Into &amp; How I Fixed Them", h2_style))
    issues = [
        (
            "KeyError: 'documents' on Plan Quota Check:",
            "TIER_LIMITS in usage_service.py uses 'documents_limit' rather than 'documents', causing 15 upload tests "
            "to fail initially. Updated document_service.py to read tier_cfg.get('documents_limit', ...).",
        ),
        (
            "Windows cp1252 Encoding in Subprocess Tests:",
            "test_docker_staging_config.py and test_live_webhooks_script.py failed in standard PowerShell due to "
            "Unicode checkmarks/emojis in stdout. Added PYTHONIOENCODING=utf-8 and encoding='utf-8' to both tests.",
        ),
        (
            "SQLite Schema Sync for New Tables &amp; Columns:",
            "Adding WorkspacePolicy, RAGBenchmarkBaseline, and new AgentStepTrace telemetry columns caused "
            "test_restoration_drill_clean_pass and local queries to flag missing schema items. Synced tables and "
            "added columns to bytherix_eam.db via Base.metadata.create_all() and ALTER TABLE.",
        ),
        (
            "Test Fixture Isolation in RAG Drift Test:",
            "Calling SessionLocal() directly inside test_rag_drift.py bypassed conftest.py's test DB override. "
            "Switched the test to accept the db fixture directly, resolving the OperationalError.",
        ),
    ]
    for title, desc in issues:
        story.append(Paragraph(f"&bull; <b>{title}</b> {desc}", bullet_style))

    # 4. Current Platform Status
    story.append(Paragraph("4. Current Platform Status", h2_style))
    statuses = [
        "Prompt &amp; Guardrail Policy Editor: System prompt override, strictness modes, blocked topics, custom DLP regex - Working",
        "Bulk KB Compliance Audit: Workspace-wide RAG + DLP sweep and ReportLab SOC-2 PDF export - Working",
        "Agent Trace Inspector: Per-step latency, token cost, guardrail badges, and retrieved chunk drawer - Working",
        "RAG Drift Monitor: Baseline pinning, regression detection, SSE alerts, and rag.drift_detected webhooks - Working",
        "API Key Auth &amp; Stripe Webhooks: is_revoked/expires_at checks and raw-body HMAC-SHA256 verification - Working",
        "Frontend Build &amp; TypeScript: npx tsc --noEmit compiles with 0 errors - Working",
        "Backend Pytest Suite: 92/92 tests passing (100% pass rate) - Working",
        "GitHub Repository: 8c77608..1fe2a8d pushed; c489e3a ready on local main - Ready to Push",
    ]
    for s in statuses:
        parts = s.rsplit(" - ", 1)
        story.append(
            Paragraph(f"&bull; <b>{parts[0].split(':')[0]}:</b>{parts[0].split(':', 1)[1]} - <b>{parts[1]}</b>", bullet_style)
        )

    # 5. What I'm Planning Next
    story.append(Paragraph("5. What I'm Planning Next", h2_style))
    next_items = [
        "1. Push Commit c489e3a &amp; Dec 1 Report: Sync the Scheduled RAG Drift feature and Dec 1 report to origin/main.",
        "2. End-to-End Browser QA: Sign into the local Next.js workspace and visually verify the Policy, Bulk Audit, Agent Trace Inspector, and RAG Drift modals across desktop and mobile viewports.",
        "3. Free Cloud Staging Deployment: Configure free-tier staging deployment (Vercel for frontend, Render/Neon for backend and PostgreSQL).",
    ]
    for item in next_items:
        story.append(Paragraph(item, bullet_style))

    # 6. Summary
    story.append(Paragraph("6. Summary", h2_style))
    summary_box = Table(
        [
            [
                Paragraph(
                    "Today I hardened Bytherix EAM's authentication, Stripe webhook HMAC verification, metrics privacy, "
                    "and plan-dynamic document quotas, and shipped four major enterprise governance features: the "
                    "Interactive Prompt &amp; Guardrail Policy Editor, Bulk Knowledge Base Audit with SOC-2 PDF Export, "
                    "Agent Workflow Trace Inspector, and Scheduled RAG Drift &amp; Regression Alerts. Every change was "
                    "validated with dedicated automated tests, bringing the backend suite to 92/92 passing with 0 "
                    "frontend TypeScript errors.",
                    body_style,
                )
            ]
        ],
        colWidths=[523],
    )
    summary_box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_LIGHT),
                ("BOX", (0, 0), (-1, -1), 0.75, COLOR_BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(summary_box)

    doc.build(story)

    for dst in (dest2, dest3):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(dest1, dst)

    reader = PdfReader(dest1)
    extracted = "\n".join(page.extract_text() or "" for page in reader.pages)
    assert "Rustam Timalsina" in extracted, "Verification failed: 'Rustam Timalsina' missing"
    assert "What I Worked On Today" in extracted, "Verification failed: Section 1 missing"
    assert "92/92" in extracted, "Verification failed: '92/92' missing"
    print(f"PDF verified ({len(reader.pages)} page(s)) and copied to all 3 locations.")


if __name__ == "__main__":
    build_pdf()
