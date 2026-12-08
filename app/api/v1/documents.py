from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from fastapi.responses import StreamingResponse, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.permissions import Permission
from app.core.security import decode_token
from app.core.tenant_context import TenantContext, require_permission
from app.db.models.document import Document
from app.db.models.chunk import DocumentChunk
from app.db.models.membership import Membership
from app.db.session import get_db
from app.schemas.document import (
    DocumentChunkOut,
    DocumentChunksResponse,
    DocumentDownloadUrlOut,
    DocumentInsightOut,
    DocumentOut,
    DocumentStatusOut,
    SynthesisExportRequest,
    SynthesisEmailRequest,
    SynthesisEmailResponse,
    DocumentBenchmarkResponse,
    BulkAuditResponse,
    RAGDriftBaselineRequest,
    RAGDriftBaselineOut,
    RAGDriftCheckRequest,
    RAGDriftCheckResponse,
)
from app.services.document_service import (
    delete_document,
    get_document_insights,
    seed_demo_document,
    upload_document,
    generate_synthesis_export,
    benchmark_document_rag,
    run_bulk_knowledge_audit,
    build_bulk_audit_pdf,
    reindex_document,
)
from app.services.rag_drift_service import RAGDriftService
from app.services.email_service import EmailService
from app.services.audit_service import AuditService
from app.integrations.object_storage.s3 import storage_service

download_security = HTTPBearer(auto_error=False)

router = APIRouter(prefix="/documents", tags=["Documents & Knowledge"])


@router.get("", response_model=List[DocumentOut])
def list_documents(
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """List all documents belonging to the caller's organization."""
    docs = db.query(Document).filter(
        Document.organization_id == context.organization.id,
        Document.status != "deleting"
    ).order_by(Document.created_at.desc()).all()
    return [DocumentOut.model_validate(d) for d in docs]


@router.post("", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def upload(
    file: UploadFile = File(...),
    title: str = Form(None),
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_UPLOAD)),
    db: Session = Depends(get_db)
):
    """Upload and enqueue a PDF document for RAG indexing (Section 8.1)."""
    user_id = context.user.id if context.user else "system"
    doc = upload_document(
        db=db,
        organization_id=context.organization.id,
        user_id=user_id,
        file=file,
        title=title
    )
    return DocumentOut.model_validate(doc)


@router.post("/seed-demo", response_model=DocumentOut, status_code=status.HTTP_201_CREATED)
def seed_demo(
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_UPLOAD)),
    db: Session = Depends(get_db)
):
    """Seed the authoritative Bytherix EAM Architecture & Policy Demo Knowledge document."""
    user_id = context.user.id if context.user else "system"
    doc = seed_demo_document(
        db=db,
        organization_id=context.organization.id,
        user_id=user_id
    )
    return DocumentOut.model_validate(doc)


@router.get("/{document_id}", response_model=DocumentOut)
def get_document(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """Get document details by ID strictly bounded by tenant."""
    doc = db.query(Document).filter(
        Document.id == document_id,
        Document.organization_id == context.organization.id
    ).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    return DocumentOut.model_validate(doc)


@router.get("/{document_id}/status", response_model=DocumentStatusOut)
def get_status(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """Get document indexing status (Section 10.2)."""
    doc = db.query(Document).filter(
        Document.id == document_id,
        Document.organization_id == context.organization.id
    ).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    return DocumentStatusOut(
        id=doc.id,
        status=doc.status,
        page_count=doc.page_count,
        error_message=doc.error_message
    )


@router.get("/{document_id}/chunks", response_model=DocumentChunksResponse)
def get_document_chunks(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """
    Retrieve extracted text chunks and vector embeddings for a document (Sections 8 & 9).
    Strictly isolated to caller's tenant organization.
    """
    doc = db.query(Document).filter(
        Document.id == document_id,
        Document.organization_id == context.organization.id,
        Document.status != "deleting"
    ).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    chunks = db.query(DocumentChunk).filter(
        DocumentChunk.document_id == document_id,
        DocumentChunk.organization_id == context.organization.id
    ).order_by(DocumentChunk.chunk_index.asc()).all()

    chunk_outs = [
        DocumentChunkOut(
            id=c.id,
            document_id=c.document_id,
            chunk_index=c.chunk_index,
            page_number=c.page_number,
            content=c.content,
            token_count=c.token_count,
            metadata_json=c.metadata_json,
            has_embedding=c.embedding is not None,
            created_at=c.created_at
        )
        for c in chunks
    ]

    return DocumentChunksResponse(
        document_id=doc.id,
        document_title=doc.title,
        filename=doc.filename,
        total_chunks=len(chunk_outs),
        chunks=chunk_outs
    )


@router.get("/{document_id}/download-url", response_model=DocumentDownloadUrlOut)
def get_download_url(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """Generate a time-limited pre-signed download / preview URL (Section 8.1 & 14)."""
    doc = db.query(Document).filter(
        Document.id == document_id,
        Document.organization_id == context.organization.id,
        Document.status != "deleting"
    ).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    storage_provider = storage_service.get_storage_provider()
    presigned_url = storage_service.generate_presigned_download_url(
        object_key=doc.object_key,
        filename=doc.filename,
        expires_in=300
    )

    if presigned_url:
        download_url = presigned_url
    else:
        # Relative endpoint for local fallback streaming
        download_url = f"/api/v1/documents/{doc.id}/download"

    AuditService.record_event(
        db=db,
        organization_id=context.organization.id,
        action="document.download_url_generated",
        resource_type="document",
        resource_id=doc.id,
        actor_email=context.user.email if context.user else "system",
        actor_id=context.user.id if context.user else None,
        severity="info",
        details={"filename": doc.filename, "storage_provider": storage_provider}
    )

    return DocumentDownloadUrlOut(
        document_id=doc.id,
        filename=doc.filename,
        download_url=download_url,
        storage_provider=storage_provider,
        expires_in_seconds=300
    )


@router.get("/{document_id}/download")
def download_document(
    document_id: str,
    token: Optional[str] = Query(None),
    auth: Optional[HTTPAuthorizationCredentials] = Depends(download_security),
    db: Session = Depends(get_db)
):
    """
    Stream document binary content directly with authentic headers (Section 8.1 & 14).
    Accepts Bearer authentication header OR signed query parameter ?token=...
    """
    raw_token = None
    if auth and auth.credentials:
        raw_token = auth.credentials
    elif token:
        raw_token = token

    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required to access document storage",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        payload = decode_token(raw_token)
        user_id = payload.get("sub")
        org_id = payload.get("org") or payload.get("org_id") or payload.get("organization_id")
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    doc = db.query(Document).filter(
        Document.id == document_id,
        Document.status != "deleting"
    ).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )

    # Multi-tenant isolation check: verify user belongs to the document's organization
    if doc.organization_id != org_id:
        membership = db.query(Membership).filter(
            Membership.user_id == user_id,
            Membership.organization_id == doc.organization_id,
            Membership.status == "active"
        ).first()
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cross-tenant access forbidden"
            )

    try:
        stream, size = storage_service.get_file_stream(doc.object_key)
    except FileNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document binary file not found in storage"
        )

    AuditService.record_event(
        db=db,
        organization_id=doc.organization_id,
        action="document.downloaded",
        resource_type="document",
        resource_id=doc.id,
        actor_email=f"user:{user_id}",
        actor_id=user_id,
        severity="info",
        details={"filename": doc.filename, "bytes": size}
    )

    headers = {
        "Content-Disposition": f'inline; filename="{doc.filename}"',
        "Content-Length": str(size),
    }
    return StreamingResponse(
        stream,
        media_type=doc.mime_type or "application/pdf",
        headers=headers
    )


@router.delete("/{document_id}", status_code=status.HTTP_200_OK)
def remove_document(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_DELETE)),
    db: Session = Depends(get_db)
):
    """Delete a document and purge vector chunks (Section 8.3)."""
    doc = db.query(Document).filter(
        Document.id == document_id,
        Document.organization_id == context.organization.id
    ).first()
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    delete_document(db, doc)
    return {"message": "Document deleted successfully"}


@router.get("/{document_id}/insights", response_model=DocumentInsightOut)
def document_insights(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """
    Generate instant executive briefing, key topics, reading time, and
    one-click suggested prompt chips from indexed vector chunks.
    """
    return get_document_insights(
        document_id=document_id,
        organization_id=context.organization.id,
        db=db
    )


@router.post("/synthesis/export", status_code=status.HTTP_200_OK)
def export_synthesis(
    request: SynthesisExportRequest,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """
    Generate and download an official multi-document synthesis briefing dossier
    in authentic ReportLab PDF or GitHub-Flavored Markdown format.
    Enforces strict multi-tenant boundary and logs an immutable audit event.
    """
    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "system"

    file_bytes, media_type, filename = generate_synthesis_export(
        organization_id=context.organization.id,
        document_ids=request.document_ids,
        db=db,
        title=request.title,
        synthesis_text=request.synthesis_text,
        export_format=request.format,
        actor_id=actor_id,
        actor_email=actor_email
    )

    return Response(
        content=file_bytes,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "Content-Type": media_type
        }
    )


@router.post("/synthesis/email", response_model=SynthesisEmailResponse, status_code=status.HTTP_200_OK)
def email_synthesis(
    request: SynthesisEmailRequest,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """
    Generate and email an official multi-document synthesis briefing dossier
    with attached ReportLab PDF to stakeholder recipient list.
    Enforces strict multi-tenant boundary and logs an immutable audit event.
    """
    if not request.recipients:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one recipient email address is required."
        )

    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "system"
    sender_name = getattr(context.user, "name", None) or actor_email

    pdf_bytes, media_type, filename = generate_synthesis_export(
        organization_id=context.organization.id,
        document_ids=request.document_ids,
        db=db,
        title=request.title,
        synthesis_text=request.synthesis_text,
        export_format="pdf",
        actor_id=actor_id,
        actor_email=actor_email
    )

    clean_recipients = [str(r).strip() for r in request.recipients if str(r).strip()]
    dossier_title = request.title or "Multi-Document Intelligence Synthesis Dossier"
    org_name = context.organization.name if context.organization else "Bytherix Enterprise"

    sent_count = EmailService.send_synthesis_dossier_email(
        recipient_emails=clean_recipients,
        organization_name=org_name,
        dossier_title=dossier_title,
        pdf_bytes=pdf_bytes,
        filename=filename,
        sender_name=sender_name,
        notes=request.notes,
        document_count=len(request.document_ids)
    )

    audit_entry = AuditService.record_event(
        db=db,
        organization_id=context.organization.id,
        action="document.synthesis_emailed",
        resource_type="document_synthesis",
        resource_id=f"syn_{context.organization.id[:8]}",
        actor_email=actor_email,
        actor_id=actor_id,
        severity="info",
        details={
            "document_ids": request.document_ids,
            "document_count": len(request.document_ids),
            "recipients": clean_recipients,
            "recipients_count": sent_count,
            "filename": filename,
            "title": dossier_title
        }
    )

    return SynthesisEmailResponse(
        success=True,
        message=f"Synthesis dossier dispatched to {sent_count} recipient(s).",
        recipients_count=sent_count,
        recipients=clean_recipients,
        filename=filename,
        dossier_title=dossier_title,
        audit_event_id=audit_entry.id if audit_entry else None
    )


@router.post("/{document_id}/benchmark", response_model=DocumentBenchmarkResponse, status_code=status.HTTP_200_OK)
def benchmark_document(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db)
):
    """
    Execute automated 5-probe RAG Triad benchmark suite for the target document.
    Evaluates Groundedness/Faithfulness, Context Relevance, Answer Relevance, and Latency,
    and seals an immutable audit trail.
    """
    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "system"

    report = benchmark_document_rag(
        document_id=document_id,
        organization_id=context.organization.id,
        db=db,
        user_email=actor_email,
        user_id=actor_id
    )
    return report


@router.post("/bulk-audit", response_model=BulkAuditResponse, status_code=status.HTTP_200_OK)
def bulk_audit_documents(
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db),
):
    """
    Sweep all active documents in the workspace in one pass:
    runs RAG Triad benchmarks + DLP PII/secret scans and records a SOC-2 / ISO 27001 audit event.
    """
    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "system"
    return run_bulk_knowledge_audit(
        organization_id=context.organization.id,
        db=db,
        user_email=actor_email,
        user_id=actor_id,
    )


@router.post("/bulk-audit/export", status_code=status.HTTP_200_OK)
def export_bulk_audit_pdf(
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db),
):
    """
    Run workspace-wide RAG + DLP compliance audit and export a signed ReportLab PDF attestation.
    """
    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "system"
    report = run_bulk_knowledge_audit(
        organization_id=context.organization.id,
        db=db,
        user_email=actor_email,
        user_id=actor_id,
    )
    pdf_bytes = build_bulk_audit_pdf(report)
    filename = "Bytherix_Workspace_Compliance_Audit.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{document_id}/drift-baseline", response_model=RAGDriftBaselineOut, status_code=status.HTTP_200_OK)
def pin_document_drift_baseline(
    document_id: str,
    data: Optional[RAGDriftBaselineRequest] = None,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db),
):
    """Pin or reset the RAG Triad baseline score for scheduled drift monitoring."""
    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "system"
    threshold = data.drift_threshold if data else 0.05
    return RAGDriftService.pin_baseline(
        document_id=document_id,
        organization_id=context.organization.id,
        db=db,
        drift_threshold=threshold,
        user_email=actor_email,
        user_id=actor_id,
    )


@router.get("/drift/baselines", response_model=List[RAGDriftBaselineOut], status_code=status.HTTP_200_OK)
def list_rag_drift_baselines(
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db),
):
    """List all pinned RAG Triad baselines and drift statuses for the organization."""
    return RAGDriftService.list_baselines(
        organization_id=context.organization.id,
        db=db,
    )


@router.post("/drift/check", response_model=RAGDriftCheckResponse, status_code=status.HTTP_200_OK)
def trigger_rag_drift_check(
    data: Optional[RAGDriftCheckRequest] = None,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_READ)),
    db: Session = Depends(get_db),
):
    """Run on-demand or scheduled RAG drift & regression check across pinned baselines."""
    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "scheduler@bytherix.com"
    doc_id = data.document_id if data else None
    return RAGDriftService.run_drift_check(
        organization_id=context.organization.id,
        db=db,
        document_id=doc_id,
        user_email=actor_email,
        user_id=actor_id,
    )


@router.post("/{document_id}/reindex", response_model=DocumentOut, status_code=status.HTTP_200_OK)
def reindex_document_endpoint(
    document_id: str,
    context: TenantContext = Depends(require_permission(Permission.DOCUMENTS_UPLOAD)),
    db: Session = Depends(get_db),
):
    """
    Re-parse and re-embed an existing document, incrementing its version (Section 8.3).
    """
    actor_id = context.user.id if context.user else "system"
    actor_email = context.user.email if context.user else "system"
    return reindex_document(
        db=db,
        document_id=document_id,
        organization_id=context.organization.id,
        user_email=actor_email,
        user_id=actor_id,
    )


