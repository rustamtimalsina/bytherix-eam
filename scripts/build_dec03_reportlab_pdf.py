import os
import shutil
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Table,
    TableStyle,
    HRFlowable,
)
from pypdf import PdfReader


def build_pdf():
    dest1 = r"C:\InternProject\bytherix-eam\Bytherix_EAM_Daily_Progress_Report_Dec3.pdf"
    dest2 = r"C:\Users\asus\OneDrive\Desktop\Bytherix_EAM_Daily_Progress_Report_Dec3.pdf"
    dest3 = r"C:\Users\asus\.gemini\antigravity\brain\2435dc4f-1042-437e-befd-903d974b9a53\Bytherix_EAM_Daily_Progress_Report_Dec3.pdf"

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
            "Developer: Rustam Timalsina | Date: December 3, 2026 | Project: Bytherix EAM | "
            "Organization: Bytherix Technology Pvt. Ltd.",
            meta_style,
        ),
        HRFlowable(width="100%", thickness=1.2, color=COLOR_ACCENT, spaceAfter=8),

        # 1. What I Worked On Today
        Paragraph("1. What I Worked On Today", h2_style),
        Paragraph(
            "Today I ran comprehensive live cloud smoke testing across the deployed Vercel frontend "
            "(https://bytherix-eam-r46z.vercel.app), Render FastAPI backend (https://bytherix-eam-api.onrender.com), "
            "and Neon PostgreSQL (pgvector) database, and inspected minor responsive UI details:",
            body_style,
        ),
    ]

    worked_items = [
        (
            "RAG AI Chat &amp; Grounded Chunk Inspector QA:",
            "Verified live streaming RAG answers against the seeded Bytherix EAM specification on Neon pgvector. "
            "Confirmed 99% Grounded / 0% Hallucination RAG Triad badge, 3 clickable citation pills, and the "
            "Grounded Chunk Inspector drawer displaying 69% cosine retrieval score and verbatim source passage.",
        ),
        (
            "Prompt &amp; Guardrail Policy Live Enforcement:",
            "Tested adding 'Project Titan' as a blocked topic in DLP Shield -> Prompt &amp; Guardrail Policy "
            "(PUT /api/v1/security/policy 200 OK). Confirmed live chat requests mentioning 'Project Titan' were "
            "blocked with HTTP 403 and a clear policy banner, then removed the test topic to keep the workspace clean.",
        ),
        (
            "RAG Drift Monitor Live Cloud QA:",
            "Executed the 5-probe RAG Triad benchmark (78.4% Composite Triad Score, Grade B Passing), pinned a "
            "drift baseline (POST .../drift-baseline 200 OK), and ran 'Run Drift Check Now' (POST /documents/drift/check "
            "200 OK), confirming HEALTHY status with 0 regression alerts and +0.0% delta.",
        ),
        (
            "Audit &amp; Compliance Export Verification:",
            "Verified live audit events in the Audit tab (rag.baseline_pinned, document.rag_benchmarked, "
            "security.guardrail_policy_updated, security.guardrail_topic_blocked, agent.workflow_started, "
            "document.seeded) and confirmed Export CSV and Export JSON (SIEM) downloads with SHA-256 checksums.",
        ),
        (
            "Repo &amp; UI Polish Audit:",
            "Committed the Dec 2 report generator (811d10e) and audited narrow-screen (~540px) UI observations "
            "(floating dock spacing near bottom edge, Audit table horizontal scroll, and EnterpriseRoiCard.tsx "
            "baseline floor).",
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
            Paragraph("Dec 2 Report Commit", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Committed scripts/build_dec02_reportlab_pdf.py to main (811d10e).", table_cell),
        ],
        [
            Paragraph("Live RAG AI Chat QA", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Verified streaming grounded answer, 99% Triad badge, and Chunk Inspector on Vercel/Render.", table_cell),
        ],
        [
            Paragraph("Live Guardrail Policy QA", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Tested blocked topic creation, HTTP 403 chat enforcement, and cleanup on live staging.", table_cell),
        ],
        [
            Paragraph("Live RAG Drift Monitor QA", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Pinned 78.4% baseline and verified Run Drift Check Now returned HEALTHY (+0.0% delta).", table_cell),
        ],
        [
            Paragraph("Live Audit &amp; SIEM Export", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Confirmed 9 live audit events and tested CSV + SIEM JSON exports with SHA-256 digests.", table_cell),
        ],
        [
            Paragraph("Narrow Viewport UI Audit", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Identified floating dock bottom-padding and verified EnterpriseRoiCard baseline floor.", table_cell),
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
            "Browser Session Isolation During Automated QA:",
            "Signing in via external Brave did not share auth tokens with the built-in QA browser pane, leaving "
            "the pane at /login. Signed in directly inside the built-in browser pane and ran all 4 smoke tests cleanly.",
        ),
        (
            "Narrow-Viewport Floating Dock Overlap:",
            "At ~540px width, the fixed bottom dock overlapped filter controls near the bottom edge. Documented "
            "increasing bottom container padding (pb-28) as a quick polish item.",
        ),
        (
            "ROI Card Baseline Count Clarity:",
            "Noticed EnterpriseRoiCard.tsx showed '4 ingested assets and 18 intelligence queries' with 1 doc "
            "uploaded; verified this is an intentional demo baseline floor in EnterpriseRoiCard.tsx.",
        ),
    ]
    for title, desc in issues:
        story.append(Paragraph(f"&bull; <b>{title}</b> {desc}", bullet_style))

    # 4. Current Platform Status
    story.append(Paragraph("4. Current Platform Status", h2_style))
    statuses = [
        "Vercel Frontend Staging: Live at https://bytherix-eam-r46z.vercel.app - Working",
        "Render Backend Staging: Live at https://bytherix-eam-api.onrender.com - Working",
        "RAG AI Chat &amp; Citations: Live streaming, 99% Grounded badge, Chunk Inspector - Working",
        "Prompt &amp; Guardrail Policy: Live topic blocking (HTTP 403) and policy persistence - Working",
        "RAG Drift Monitor: Baseline pinning and live regression checks - Working",
        "Audit &amp; SIEM Exports: Live event trail + SHA-256 CSV and JSON downloads - Working",
        "GitHub Repository: Local commit 811d10e ready to push to origin/main - Ready to Push",
    ]
    for s in statuses:
        parts = s.rsplit(" - ", 1)
        story.append(
            Paragraph(f"&bull; <b>{parts[0].split(':')[0]}:</b>{parts[0].split(':', 1)[1]} - <b>{parts[1]}</b>", bullet_style)
        )

    # 5. What I'm Planning Next
    story.append(Paragraph("5. What I'm Planning Next", h2_style))
    next_items = [
        "1. Push Report Scripts: Push 811d10e and the Dec 3 report generator to origin/main.",
        "2. Optional Dock Padding Polish: Add extra bottom padding (pb-28) on narrow viewports so the floating dock never overlaps bottom elements.",
        "3. Internship Review Demo: Deliver final live walkthrough on https://bytherix-eam-r46z.vercel.app.",
    ]
    for item in next_items:
        story.append(Paragraph(item, bullet_style))

    # 6. Summary
    story.append(Paragraph("6. Summary", h2_style))
    summary_box = Table(
        [
            [
                Paragraph(
                    "Today I ran end-to-end live cloud smoke tests on Bytherix EAM across Vercel, Render, and Neon "
                    "PostgreSQL. All four core workflows - RAG AI Chat with Chunk Inspector, Prompt &amp; Guardrail "
                    "Policy blocking, RAG Drift Monitor baseline checks, and Audit CSV/SIEM JSON exports - passed "
                    "with zero unexpected network or console errors.",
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
    assert "bytherix-eam-r46z.vercel.app" in extracted, "Verification failed: Vercel URL missing"
    print(f"PDF verified ({len(reader.pages)} page(s)) and copied to all 3 locations.")


if __name__ == "__main__":
    build_pdf()
