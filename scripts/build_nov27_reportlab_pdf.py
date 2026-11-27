import os
import shutil
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pypdf import PdfReader

def build_pdf():
    dest1 = r"C:\InternProject\bytherix-eam\Bytherix_EAM_Daily_Progress_Report_Nov27.pdf"
    dest2 = r"C:\Users\asus\OneDrive\Desktop\Bytherix_EAM_Daily_Progress_Report_Nov27.pdf"
    dest3 = r"C:\Users\asus\.gemini\antigravity\brain\2435dc4f-1042-437e-befd-903d974b9a53\Bytherix_EAM_Daily_Progress_Report_Nov27.pdf"

    # A4: 595.27 x 841.89 points
    # Margins: 36pt (0.5 in) left/right, 22pt top/bottom
    doc = SimpleDocTemplate(
        dest1,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=22,
        bottomMargin=22
    )

    styles = getSampleStyleSheet()

    COLOR_PRIMARY = colors.HexColor("#1e1b4b")  # Deep Bytherix Navy
    COLOR_TEXT = colors.HexColor("#374151")     # Slate 700
    COLOR_DARK = colors.HexColor("#111827")     # Slate 900
    COLOR_BORDER = colors.HexColor("#e5e7eb")   # Slate 200
    COLOR_BG_LIGHT = colors.HexColor("#f9fafb") # Slate 50

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15.0,
        leading=19.0,
        textColor=COLOR_DARK,
        spaceAfter=2
    )

    meta_style = ParagraphStyle(
        'DocMeta',
        fontName='Helvetica-Bold',
        fontSize=8.3,
        leading=11.0,
        textColor=colors.HexColor("#4b5563"),
        spaceAfter=3
    )

    h2_style = ParagraphStyle(
        'SectionH2',
        fontName='Helvetica-Bold',
        fontSize=9.3,
        leading=12.2,
        textColor=COLOR_PRIMARY,
        spaceBefore=3.0,
        spaceAfter=1.8,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.2,
        leading=9.2,
        textColor=COLOR_TEXT,
        spaceAfter=1.5
    )

    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.0,
        leading=8.8,
        textColor=COLOR_TEXT,
        spaceAfter=1.2
    )

    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=6.5,
        leading=7.8,
        textColor=COLOR_TEXT
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=6.5,
        leading=7.8,
        textColor=COLOR_DARK
    )

    table_hdr = ParagraphStyle(
        'TableHdr',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=6.8,
        leading=8.2,
        textColor=colors.white
    )

    badge_completed = ParagraphStyle(
        'BadgeCompleted',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=6.3,
        leading=7.5,
        textColor=colors.HexColor("#065f46"),
        alignment=1
    )

    story = []

    # Title & Metadata
    story.append(Paragraph("Bytherix EAM — Daily Progress Report", title_style))
    story.append(Paragraph("<b>Developer:</b> Rustam Timalsina &nbsp;|&nbsp; <b>Date:</b> November 27, 2026 &nbsp;|&nbsp; <b>Project:</b> Bytherix EAM &nbsp;|&nbsp; <b>Organization:</b> Bytherix Technology Pvt. Ltd.", meta_style))

    divider = Table([['']], colWidths=[523], rowHeights=[1])
    divider.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 1.0, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(divider)
    story.append(Spacer(1, 2.5))

    # =========================================================================
    # PAGE 1
    # =========================================================================
    # 1. What I Worked On Today
    story.append(Paragraph("1. What I Worked On Today", h2_style))
    story.append(Spacer(1, 1))

    intro_text = (
        "Today I focused on building the email dispatch feature for document synthesis, adding a multi-event webhook simulator, creating an ROI calculator card on the dashboard, adding an interactive role switcher, and fixing a frontend 500 error:"
    )
    story.append(Paragraph(intro_text, body_style))

    worked_bullets = [
        "<b>Document Synthesis Email Dispatch:</b> Added a backend endpoint (<code>POST /api/v1/documents/synthesis/email</code>) that takes synthesized document insights, generates a ReportLab PDF attachment, and sends it directly via Gmail SMTP. Built the frontend modal (<code>EmailSynthesisModal.tsx</code>) where users can pick documents, add notes, enter recipient emails, and click send. Tested it live and verified that the real email and PDF arrived in the inbox.",
        "<b>Multi-Event Webhook Simulator:</b> Updated our webhook testing endpoint to support different event types (<code>ping</code>, <code>dlp.violation</code>, <code>model.promoted</code>). Added HMAC-SHA256 request signing so external receivers can verify the payload. Added preview cards formatted for Slack and Discord. Also wrote a small local receiver script (<code>scripts/start_webhook_listener.py</code>) on port 8765 to test deliveries locally without needing external tools.",
        "<b>Enterprise ROI Calculator Card:</b> Created a new dashboard card (<code>EnterpriseRoiCard.tsx</code>) in the Documents tab. It calculates estimated analyst hours saved based on ingested documents and chat queries, and converts that into dollar savings with an interactive hourly rate slider ($25 to $180/hr). Included monthly and annual views and a 1-click button to copy the summary.",
        "<b>Role Switcher ('View As...'):</b> Added a role simulator dropdown in the top header (<code>RoleSimulatorBar.tsx</code>). It lets you switch the UI between Owner, AI/ML Engineer, Developer, Compliance Auditor, and Viewer so you can see how permissions and UI restrictions work for different team roles without logging in and out.",
        "<b>Next.js Favicon 500 Fix:</b> Found and fixed an issue where Next.js was returning a 500 error on <code>/favicon.ico</code> because of a duplicate file in <code>src/app/</code>. Removed the duplicate and verified the favicon now returns 200 OK. Ran <code>npm run build</code> to confirm the production build passes with zero errors.",
        "<b>Testing and Commits:</b> Ran the backend test suite (85 tests passing). Committed and pushed all code to GitHub <code>origin/main</code>."
    ]

    for bullet in worked_bullets:
        story.append(Paragraph(f"• {bullet}", bullet_style))

    story.append(Spacer(1, 2.5))

    # 2. Completed Tasks
    story.append(Paragraph("2. Completed Tasks", h2_style))
    story.append(Spacer(1, 1))

    table_data = [
        [
            Paragraph("Task", table_hdr),
            Paragraph("Status", table_hdr),
            Paragraph("Details", table_hdr)
        ],
        [
            Paragraph("Synthesis Email Sending", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Built backend endpoint with PDF attachment generation and frontend modal; verified real email delivery.", table_cell)
        ],
        [
            Paragraph("Webhook Event Simulator", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Added support for ping, DLP alerts, and model promotion events with Slack and Discord card previews.", table_cell)
        ],
        [
            Paragraph("HMAC-SHA256 Signing", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Added signature headers so receiving webhooks can cryptographically verify payloads.", table_cell)
        ],
        [
            Paragraph("Local Webhook Receiver", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Wrote a standalone Python receiver script on port 8765 for local end-to-end webhook testing.", table_cell)
        ],
        [
            Paragraph("ROI Calculator Card", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Built a dashboard card calculating hours and money saved with an interactive hourly rate slider.", table_cell)
        ],
        [
            Paragraph("Role Simulator Bar", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Added a header dropdown to test UI permissions as Owner, Developer, Auditor, or Viewer.", table_cell)
        ],
        [
            Paragraph("Favicon 500 Fix", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Removed duplicate favicon file in Next.js app router to fix internal server errors.", table_cell)
        ],
        [
            Paragraph("Production Build Check", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Ran Next.js production build (npm run build) and confirmed 0 compilation errors across all pages.", table_cell)
        ],
        [
            Paragraph("Pytest Suite Run", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Ran full backend test suite: 85 passed, 0 failed (100% pass rate).", table_cell)
        ],
        [
            Paragraph("GitHub Synchronization", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Pushed all tested commits to remote main branch.", table_cell)
        ]
    ]

    t = Table(table_data, colWidths=[120, 68, 335])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), COLOR_PRIMARY),
        ('ALIGN', (1, 1), (1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('INNERGRID', (0, 0), (-1, -1), 0.35, COLOR_BORDER),
        ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#94a3b8")),
        ('TOPPADDING', (0, 0), (-1, -1), 1.4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1.4),
        ('LEFTPADDING', (0, 0), (-1, -1), 3.5),
        ('RIGHTPADDING', (0, 0), (-1, -1), 3.5),
        ('BACKGROUND', (0, 1), (-1, 1), colors.white),
        ('BACKGROUND', (0, 2), (-1, 2), COLOR_BG_LIGHT),
        ('BACKGROUND', (0, 3), (-1, 3), colors.white),
        ('BACKGROUND', (0, 4), (-1, 4), COLOR_BG_LIGHT),
        ('BACKGROUND', (0, 5), (-1, 5), colors.white),
        ('BACKGROUND', (0, 6), (-1, 6), COLOR_BG_LIGHT),
        ('BACKGROUND', (0, 7), (-1, 7), colors.white),
        ('BACKGROUND', (0, 8), (-1, 8), COLOR_BG_LIGHT),
        ('BACKGROUND', (0, 9), (-1, 9), colors.white),
        ('BACKGROUND', (0, 10), (-1, 10), COLOR_BG_LIGHT),
    ]))
    story.append(t)
    story.append(Spacer(1, 2.5))

    # 3. Issues I Ran Into & How I Fixed Them
    story.append(Paragraph("3. Issues I Ran Into & How I Fixed Them", h2_style))
    story.append(Spacer(1, 1))

    issues_bullets = [
        "<b>404 Not Found When Testing Email Dispatch:</b> The backend server was started before the new email route was added to the code. Because the server had not reloaded the routes, it returned 404. Restarted the backend server with auto-reload enabled, and the route responded properly.",
        "<b>Local Webhook Showing Connection Failed:</b> Testing the webhook against <code>http://127.0.0.1:8765/webhook</code> gave a connection error because no process was listening on that port. Created a small Python listener script (<code>scripts/start_webhook_listener.py</code>) to run in the background, which solved the issue and returned HTTP 200.",
        "<b>GitHub Push Rejected Due to Slack URL Format:</b> GitHub secret scanning blocked a push because a placeholder Slack URL matched the format of a real Slack token. Replaced the token placeholder with generic text (<code>YOUR_WORKSPACE/YOUR_CHANNEL/YOUR_SLACK_TOKEN</code>), which allowed the push to succeed.",
        "<b>500 Error on <code>/favicon.ico</code>:</b> Next.js App Router threw an internal error because <code>favicon.ico</code> existed in both <code>src/app/</code> and <code>public/</code>. Deleted the duplicate in <code>src/app/</code>, allowing Next.js to serve the static icon cleanly from <code>public/</code>."
    ]

    for bullet in issues_bullets:
        story.append(Paragraph(f"• {bullet}", bullet_style))

    # PageBreak between Page 1 and Page 2
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2
    # =========================================================================
    # 4. Current Platform Status
    story.append(Paragraph("4. Current Platform Status", h2_style))
    story.append(Spacer(1, 1))

    status_items = [
        "Synthesis Email Dispatch: Generates ReportLab PDF and sends via Gmail SMTP — <b>Working</b>",
        "Webhooks System: HMAC-SHA256 signatures, multi-event simulations, Slack/Discord card previews — <b>Working</b>",
        "ROI Calculator: Live calculation of hours and dollar savings with adjustable rate slider — <b>Working</b>",
        "Role Switcher: Instant permission switching between Owner, ML Engineer, Developer, Auditor, and Viewer — <b>Working</b>",
        "DLP Security: Automatic redaction for Nepal Citizenship, PAN, and credit cards in chat — <b>Working</b>",
        "Model Registry & Arena: Dual-model inference, drift monitoring, and lifecycle promotion — <b>Working</b>",
        "Backend Tests: 85/85 pytest tests passing (100% pass rate) — <b>Working</b>",
        "Frontend Build: Next.js production build compiles cleanly with zero TypeScript errors — <b>Working</b>",
        "GitHub Repository: Synced with remote origin/main — <b>Up to Date</b>",
        "Split citation viewer: Verbatim highlights, confidence scores, embedded chunk inspector — <b>Working</b>",
        "Hybrid RAG pipeline: PDF parsing, chunking, pgvector HNSW embeddings, DLP scan, and streaming citations — <b>Working</b>",
        "Knowledge graph: Interactive vector canvas, node clustering, similarity threshold slider — <b>Working</b>",
        "Developer API Portal: Interactive sandbox, code snippets, live endpoint execution — <b>Working</b>",
        "Stripe billing & invoices: Checkout sessions, webhook deduplication, PDF receipts — <b>Working</b>",
        "Turnkey demo workspace: Instant seeder with 10 enterprise PDFs, vector chunks, and MLOps models — <b>Working</b>"
    ]

    for item in status_items:
        story.append(Paragraph(f"✓ {item}", bullet_style))

    story.append(Spacer(1, 2.5))

    # 5. What I'm Planning Next
    story.append(Paragraph("5. What I'm Planning Next", h2_style))
    story.append(Spacer(1, 1))

    tomorrow_items = [
        "<b>Free Cloud Staging Setup:</b> Configure deployment files for free hosting (Next.js frontend on Vercel, FastAPI backend and PostgreSQL on Render/Neon).",
        "<b>Multi-Format Exports:</b> Add support for exporting multi-document synthesis into formatted slide decks or CSV/Excel files.",
        "<b>Test Suite Expansion:</b> Add automated frontend and backend integration tests covering the new ROI calculator and role switcher."
    ]

    for i, item in enumerate(tomorrow_items, 1):
        story.append(Paragraph(f"{i}. {item}", bullet_style))

    story.append(Spacer(1, 3.0))

    # 6. Summary Box
    story.append(Paragraph("6. Summary", h2_style))
    story.append(Spacer(1, 1))

    summary_text = (
        "Today I implemented the multi-document synthesis email dispatch feature with ReportLab PDF attachments and verified real delivery via Gmail SMTP. I expanded the webhook system with multi-event simulations (ping, DLP alerts, model promotion), HMAC-SHA256 verification, and a local testing receiver on port 8765. I also built the Enterprise ROI calculator with an adjustable rate slider and an interactive role switcher to test UI permissions across 5 roles. Finally, I resolved a Next.js duplicate favicon bug, confirmed a clean production build, verified all 85 pytest tests pass, and pushed all updates to GitHub."
    )

    summary_table = Table([[Paragraph(summary_text, body_style)]], colWidths=[523])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#cbd5e1")),
        ('TOPPADDING', (0, 0), (-1, -1), 3.0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3.0),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(summary_table)

    # Build PDF
    doc.build(story)

    for d in [dest2, dest3]:
        try:
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copyfile(dest1, d)
        except Exception as e:
            print(f"Warning copying to {d}: {e}")

    print(f"Generated: {dest1}")
    print(f"Copied to: {dest2}")
    print(f"Copied to: {dest3}")

    reader = PdfReader(dest1)
    page_count = len(reader.pages)
    print(f"=== VERIFIED PDF PAGE COUNT: {page_count} PAGES ===")
    assert page_count == 2, f"Expected 2 pages, got {page_count}"

if __name__ == "__main__":
    build_pdf()
