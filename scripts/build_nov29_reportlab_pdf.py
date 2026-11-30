import os
import shutil
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pypdf import PdfReader

def build_pdf():
    dest1 = r"C:\InternProject\bytherix-eam\Bytherix_EAM_Daily_Progress_Report_Nov29.pdf"
    dest2 = r"C:\Users\asus\OneDrive\Desktop\Bytherix_EAM_Daily_Progress_Report_Nov29.pdf"
    dest3 = r"C:\Users\asus\.gemini\antigravity\brain\2435dc4f-1042-437e-befd-903d974b9a53\Bytherix_EAM_Daily_Progress_Report_Nov29.pdf"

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

    COLOR_PRIMARY = colors.HexColor("#1e293b")  # Clean Slate Navy (professional executive)
    COLOR_TEXT = colors.HexColor("#334155")     # Slate 700
    COLOR_DARK = colors.HexColor("#0f172a")     # Slate 900
    COLOR_BORDER = colors.HexColor("#e2e8f0")   # Slate 200
    COLOR_BG_LIGHT = colors.HexColor("#f8fafc") # Slate 50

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
        textColor=colors.HexColor("#475569"),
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
    story.append(Paragraph("Bytherix EAM - Daily Progress Report", title_style))
    story.append(Paragraph("<b>Developer:</b> Rustam Timalsina &nbsp;|&nbsp; <b>Date:</b> November 29, 2026 &nbsp;|&nbsp; <b>Project:</b> Bytherix EAM &nbsp;|&nbsp; <b>Organization:</b> Bytherix Technology Pvt. Ltd.", meta_style))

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
        "Today I focused on building the Grounded RAG Document Chunk Inspector and interactive citations in Chat Intelligence, creating a 5-stage live document ingestion pipeline tracker directly below the dropzone, refining the Enterprise Knowledge Library heading typography, integrating role simulation into the global command palette, and verifying complete platform stability:"
    )
    story.append(Paragraph(intro_text, body_style))

    worked_bullets = [
        "<b>Grounded RAG Document Chunk Inspector & Interactive Citations:</b> Replaced plain text sources in Chat Intelligence with compact, interactive citation chips (<code>[1] Document.pdf - p. 4 - 94% Match</code>). Updated Markdown answer rendering so inline citations (<code>[1]</code>, <code>[Page X]</code>, <code>[Source: ...]</code>) are clickable badges. Built a slide-over drawer (<code>CitationInspectorDrawer.tsx</code>) displaying verbatim extracted text, cosine retrieval score, 1536-dim vector metrics, token count, SHA-256 deduplication hash with 1-click copy, multi-chunk tabs (<code>#1</code>, <code>#2</code>, <code>#3</code>), and prompt follow-up triggers.",
        "<b>5-Stage Live Document Ingestion Pipeline Tracker:</b> Engineered a responsive visual stepper (<code>IngestionPipelineTracker.tsx</code>) rendered directly below the dropzone during PDF ingestion. Tracks: (1) Header & SHA-256 Validation, (2) PII Sanitization, (3) Semantic Boundary Chunking, (4) 1536-dim Embeddings, and (5) pgvector HNSW Partitioning. Paced stage cadence (~850ms/stage), held completion for 2.2s, and implemented clean auto-dismissal on completion.",
        "<b>Executive Typography & Heading Polish:</b> Refined the Enterprise Knowledge Library heading. Removed distracting text shimmers and cursor blocks in favor of high-contrast executive typography (<code>text-slate-900 dark:text-white</code>) paired with an animated live status beacon badge (<code>KNOWLEDGE INGESTION ENGINE</code>).",
        "<b>Global Command Palette (Cmd+K / Ctrl+K) Role Actions:</b> Integrated the Role Simulator directly into the omnibar modal (<code>CommandPaletteModal.tsx</code>) for instant switching between 5 roles via keyboard navigation. Added document search and a mobile search trigger icon.",
        "<b>Testing, Verification, and Git Synchronization:</b> Validated changes with TypeScript (<code>npx tsc --noEmit</code> - 0 errors) and backend pytest suites (100% pass). Merged feature branch <code>feat/rag-citation-inspector</code> into <code>main</code> and pushed all 11 commits to GitHub <code>origin/main</code>."
    ]

    for bullet in worked_bullets:
        story.append(Paragraph(f"&bull; {bullet}", bullet_style))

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
            Paragraph("Grounded Chunk Inspector Drawer", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Slide-over drawer with verbatim quote, cosine score, vector telemetry, SHA-256 hash copy, and prompt follow-up.", table_cell)
        ],
        [
            Paragraph("Interactive Citation Chips", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Replaced vertical text cards with compact horizontal pills below answers and clickable inline Markdown citations.", table_cell)
        ],
        [
            Paragraph("5-Stage Ingestion Pipeline Tracker", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Multi-stage visual pipeline tracker below dropzone with paced cadence and clean automatic dismissal.", table_cell)
        ],
        [
            Paragraph("Executive Heading Typography", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("High-contrast executive styling with live beacon badge; eliminated color mismatches and distracting animations.", table_cell)
        ],
        [
            Paragraph("Omnibar Role Simulator Actions", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Integrated 5 role simulator actions and document search into Cmd+K palette with keyboard navigation.", table_cell)
        ],
        [
            Paragraph("Mobile Search Trigger", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Added responsive search trigger icon in mobile navbar next to the role pill.", table_cell)
        ],
        [
            Paragraph("TypeScript Typecheck", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Ran npx tsc --noEmit across entire frontend codebase: 0 compilation errors.", table_cell)
        ],
        [
            Paragraph("Backend Pytest Execution", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Ran unit and RAG evaluation tests; all tests passed cleanly with 100% pass rate.", table_cell)
        ],
        [
            Paragraph("Git Merge & Fast-Forward", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Merged feat/rag-citation-inspector into main via clean fast-forward.", table_cell)
        ],
        [
            Paragraph("GitHub Synchronization", table_cell_bold),
            Paragraph("Completed", badge_completed),
            Paragraph("Pushed 11 commits (1cf96c0..35b09b7) to origin/main on GitHub (rustamtimalsina/bytherix-eam).", table_cell)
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
        "<b>Localhost Ingestion Completing Too Fast:</b> FastAPI processes small PDF uploads in ~250ms on localhost. Because the UI tracker completed almost instantly, the human eye could not register the verification stages. Added a deliberate multi-second paced progression (~850ms per stage) with a 2.2s completion hold before auto-dismissal so users can visually verify each pipeline stage.",
        "<b>Heading Color Mismatch in Light Mode:</b> A previous text gradient caused the word 'Knowledge' to appear purple/blue while 'Enterprise' and 'Library' were black, creating an inconsistent look in light mode. Removed the three-stop gradient and applied uniform, high-contrast typography (<code>text-slate-900 dark:text-white</code>) with a subtle live beacon pill.",
        "<b>Chat Squeezing in Split View:</b> Opening side-by-side split view on desktop squeezed the chat window horizontally. Implemented a dedicated slide-over drawer (<code>CitationInspectorDrawer.tsx</code>) with backdrop blur that slides in from the right edge without disrupting the main chat message flow.",
        "<b>Apparent '6 Servers Running' Confusion:</b> The Antigravity task monitor listed 6 running tasks because one-off healthcheck curl commands (<code>Invoke-WebRequest</code>) had remained registered as background tasks. Cleaned up the stale task IDs, confirming that only the 2 primary application servers (FastAPI port 8000, Next.js port 3000) and 1 webhook listener (port 8765) are running."
    ]

    for bullet in issues_bullets:
        story.append(Paragraph(f"&bull; {bullet}", bullet_style))

    # PageBreak between Page 1 and Page 2
    story.append(PageBreak())

    # =========================================================================
    # PAGE 2
    # =========================================================================
    # 4. Current Platform Status
    story.append(Paragraph("4. Current Platform Status", h2_style))
    story.append(Spacer(1, 1))

    status_items = [
        "Grounded Chunk Inspector: Slide-over drawer with verbatim passage, cosine score, vector metrics, and SHA-256 hash - <b>Working</b>",
        "Interactive Citations: Clickable inline Markdown tags and compact source pills below chat answers - <b>Working</b>",
        "Ingestion Pipeline Tracker: 5-stage paced visual progress tracker with auto-dismissal - <b>Working</b>",
        "Knowledge Library Heading: Executive high-contrast typography with live status beacon - <b>Working</b>",
        "Global Command Palette: Role simulator, document search, and keyboard navigation via Cmd+K / Ctrl+K - <b>Working</b>",
        "Role Simulator: Instant permission switching between Owner, ML Engineer, Developer, Auditor, and Viewer - <b>Working</b>",
        "DLP Security & Redaction: Real-time masking of Nepal Citizenship, PAN, and credit cards in chat - <b>Working</b>",
        "Synthesis Email Dispatch: ReportLab PDF generation and direct Gmail SMTP dispatch - <b>Working</b>",
        "Webhooks System: HMAC-SHA256 signatures, multi-event simulations, Slack/Discord card previews - <b>Working</b>",
        "ROI Calculator: Live calculation of hours and dollar savings with adjustable rate slider - <b>Working</b>",
        "Model Registry & Arena: Dual-model inference, drift monitoring, and lifecycle promotion - <b>Working</b>",
        "Frontend Build & TypeScript: npx tsc --noEmit compiles with 0 errors - <b>Working</b>",
        "Backend Pytest Suite: All tests passing (100% pass rate) - <b>Working</b>",
        "GitHub Repository: Fully synchronized with origin/main - <b>Up to Date</b>"
    ]

    for item in status_items:
        story.append(Paragraph(f"&bull; {item}", bullet_style))

    story.append(Spacer(1, 2.5))

    # 5. What I'm Planning Next
    story.append(Paragraph("5. What I'm Planning Next", h2_style))
    story.append(Spacer(1, 1))

    tomorrow_items = [
        "<b>Multi-Document Synthesis Slide/Deck Export:</b> Extend the document synthesis modal to export summarized insights into presentation slide formats or executive briefing sheets.",
        "<b>Audit Log CSV & Compliance Export:</b> Add 1-click export of system audit trails and DLP violation logs formatted for external compliance auditors.",
        "<b>Free Cloud Staging Deployment:</b> Prepare deployment configurations for free hosting (Vercel for frontend, Render/Neon for backend and PostgreSQL)."
    ]

    for i, item in enumerate(tomorrow_items, 1):
        story.append(Paragraph(f"{i}. {item}", bullet_style))

    story.append(Spacer(1, 3.0))

    # 6. Summary Box
    story.append(Paragraph("6. Summary", h2_style))
    story.append(Spacer(1, 1))

    summary_text = (
        "Today I delivered the Grounded RAG Document Chunk Inspector and interactive citations in Chat Intelligence, giving users verbatim text transparency, cosine similarity retrieval scoring, and cryptographic SHA-256 hash provenance for every AI answer. I built the responsive 5-stage live document ingestion pipeline tracker directly below the dropzone with paced cadence and clean auto-dismissal. I polished the Enterprise Knowledge Library heading typography for an authoritative executive aesthetic, and wired role switching into the global command palette. Finally, I validated the entire codebase with TypeScript checks and backend pytest suites, merged the feature into main, and pushed all 11 commits to GitHub."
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
