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
    dest1 = r"C:\InternProject\bytherix-eam\Bytherix_EAM_Daily_Progress_Report_Dec2.pdf"
    dest2 = r"C:\Users\asus\OneDrive\Desktop\Bytherix_EAM_Daily_Progress_Report_Dec2.pdf"
    dest3 = r"C:\Users\asus\.gemini\antigravity\brain\2435dc4f-1042-437e-befd-903d974b9a53\Bytherix_EAM_Daily_Progress_Report_Dec2.pdf"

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
            "Developer: Rustam Timalsina | Date: December 2, 2026 | Project: Bytherix EAM | "
            "Organization: Bytherix Technology Pvt. Ltd.",
            meta_style,
        ),
        HRFlowable(width="100%", thickness=1.2, color=COLOR_ACCENT, spaceAfter=8),

        # 1. What I Worked On Today
        Paragraph("1. What I Worked On Today", h2_style),
        Paragraph(
            "Today I verified the new enterprise governance features across desktop and mobile, fixed a mobile "
            "layout issue in the Agents Execution Trace panel, prepared free cloud staging configurations, and "
            "deployed Bytherix EAM live on Neon, Render, and Vercel:",
            body_style,
        ),
    ]

    worked_items = [
        (
            "Mobile Agent Trace Layout Fix (39e97d4):",
            "Fixed the Agents tab dual-pane container in frontend/src/app/page.tsx where a fixed h-[600px] "
            "overflow-hidden wrapper and unbounded history list pushed the Step-by-Step Trace panel off the "
            "bottom on mobile screens. Updated to min-h-[600px] md:h-[600px] with max-h-56 md:max-h-none on the "
            "history list, verified with npx tsc --noEmit (0 errors).",
        ),
        (
            "Free Cloud Staging Configuration (dd7967c):",
            "Created render.yaml (free-tier Python web service blueprint with /health probe), frontend/vercel.json "
            "(Next.js build config), and docs/FREE_CLOUD_STAGING_GUIDE.md for zero-cost staging deployment.",
        ),
        (
            "Setuptools Build Fix for Render (6f1b539):",
            "Scoped [tool.setuptools.packages.find] in pyproject.toml to include = ['app*'] so Render's pip "
            "build cleanly packages the backend without colliding with frontend/ or nginx/.",
        ),
        (
            "Live Cloud Deployment (Neon + Render + Vercel):",
            "Provisioned Neon PostgreSQL with pgvector extension, deployed the FastAPI backend to "
            "https://bytherix-eam-api.onrender.com (configured Gemini AQ. key and DATABASE_URL), and deployed "
            "the Next.js frontend to https://bytherix-eam-r46z.vercel.app.",
        ),
        (
            "End-to-End Live Verification:",
            "Created a fresh tenant workspace via /signup on the live Vercel app, seeded demo knowledge into "
            "Neon pgvector, verified Bulk Knowledge Base Audit (5 docs, 107 chunks, DLP findings), and confirmed "
            "Agent Trace Inspector telemetry (ms, tokens, guardrail status) works on both desktop and mobile.",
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
            Paragraph("Mobile Agent Trace Fix", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Fixed responsive container height and history list scroll cap in page.tsx (39e97d4).", table_cell),
        ],
        [
            Paragraph("Cloud Staging Configs", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Added render.yaml, frontend/vercel.json, and FREE_CLOUD_STAGING_GUIDE.md (dd7967c).", table_cell),
        ],
        [
            Paragraph("Render Build Fix", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Scoped setuptools package discovery to app* in pyproject.toml (6f1b539).", table_cell),
        ],
        [
            Paragraph("Neon PostgreSQL Setup", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Provisioned Neon DB with pgvector extension and connected Render backend.", table_cell),
        ],
        [
            Paragraph("Render &amp; Vercel Deploy", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Live backend on onrender.com and live frontend on bytherix-eam-r46z.vercel.app.", table_cell),
        ],
        [
            Paragraph("Live Cloud QA", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("Verified signup, pgvector seeding, Bulk Audit, and mobile/desktop Agent Trace Inspector.", table_cell),
        ],
        [
            Paragraph("TypeScript &amp; Git Sync", table_cell_bold),
            Paragraph("Completed", table_status),
            Paragraph("npx tsc --noEmit passed with 0 errors; all commits pushed to GitHub origin/main.", table_cell),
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
            "Agent Trace Hidden on Mobile:",
            "On mobile viewports, the 6 execution log cards filled the entire 600px container, hiding the trace "
            "timeline below. Added max-h-56 on mobile for the log list and changed the outer wrapper to min-h-[600px].",
        ),
        (
            "Render Setuptools Flat-Layout Error:",
            "pip install failed on Render because setuptools detected app, nginx, and frontend at the root. "
            "Added [tool.setuptools.packages.find] include = ['app*'] to pyproject.toml.",
        ),
        (
            "Neon Password Auth &amp; Vercel Env Type:",
            "Initial Render startup failed due to masked asterisks in DATABASE_URL, and Vercel blocked saving "
            "NEXT_PUBLIC_API_URL as a Secret. Revealed the real Neon password in Render and recreated the Vercel "
            "env var as Config with cache-disabled redeploy.",
        ),
        (
            "CORS Fetch to Placeholder URL:",
            "Vercel initially called your-render-url.onrender.com before updating NEXT_PUBLIC_API_URL to "
            "bytherix-eam-api.onrender.com/api/v1 and redeploying.",
        ),
    ]
    for title, desc in issues:
        story.append(Paragraph(f"&bull; <b>{title}</b> {desc}", bullet_style))

    # 4. Current Platform Status
    story.append(Paragraph("4. Current Platform Status", h2_style))
    statuses = [
        "Vercel Frontend Staging: Live at https://bytherix-eam-r46z.vercel.app - Working",
        "Render Backend Staging: Live at https://bytherix-eam-api.onrender.com (/health 200 OK) - Working",
        "Neon PostgreSQL + pgvector: Tables auto-created and document indexing verified - Working",
        "Agent Trace Inspector: Per-step ms, tokens, guardrail status on Desktop &amp; Mobile - Working",
        "Bulk Knowledge Base Audit: Multi-doc RAG + DLP sweep &amp; SOC-2 PDF export - Working",
        "Frontend TypeScript Check: npx tsc --noEmit compiles with 0 errors - Working",
        "GitHub Repository: Synced with origin/main (up to 6f1b539) - Up to Date",
    ]
    for s in statuses:
        parts = s.rsplit(" - ", 1)
        story.append(
            Paragraph(f"&bull; <b>{parts[0].split(':')[0]}:</b>{parts[0].split(':', 1)[1]} - <b>{parts[1]}</b>", bullet_style)
        )

    # 5. What I'm Planning Next
    story.append(Paragraph("5. What I'm Planning Next", h2_style))
    next_items = [
        "1. Live Cloud Smoke Tests: Test RAG AI chat, Prompt &amp; Guardrail Policy, and RAG Drift Monitor on the live Vercel + Render deployment.",
        "2. Render Env Polish: Verify FRONTEND_URL on Render matches https://bytherix-eam-r46z.vercel.app and LLM_MODEL is set to gemini-2.5-flash.",
        "3. Internship Review Prep: Prepare demo walkthrough script covering multi-tenancy, DLP, RAG Triad, and governed agents.",
    ]
    for item in next_items:
        story.append(Paragraph(item, bullet_style))

    # 6. Summary
    story.append(Paragraph("6. Summary", h2_style))
    summary_box = Table(
        [
            [
                Paragraph(
                    "Today I fixed the mobile layout bug in the Agents Trace Inspector, resolved Render setuptools "
                    "packaging and Vercel environment configuration issues, and successfully deployed Bytherix EAM "
                    "to free cloud staging across Neon (PostgreSQL + pgvector), Render (FastAPI), and Vercel (Next.js). "
                    "Verified live multi-tenant workspace provisioning, document indexing, and mobile/desktop agent "
                    "trace telemetry on the production staging URLs.",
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
    assert "bytherix-eam-api.onrender.com" in extracted, "Verification failed: Render URL missing"
    print(f"PDF verified ({len(reader.pages)} page(s)) and copied to all 3 locations.")


if __name__ == "__main__":
    build_pdf()
