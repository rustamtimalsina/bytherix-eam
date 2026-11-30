from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr


class DocumentOut(BaseModel):
    id: str
    organization_id: str
    title: str
    filename: str
    file_size_bytes: int
    mime_type: str
    checksum: Optional[str] = None
    status: str
    page_count: int
    error_message: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentStatusOut(BaseModel):
    id: str
    status: str
    page_count: int
    error_message: Optional[str] = None


class DocumentDownloadUrlOut(BaseModel):
    """Pre-signed download / preview URL response contract (Section 8.1 & 14)."""
    document_id: str
    filename: str
    download_url: str
    storage_provider: str  # "minio", "s3", or "local"
    expires_in_seconds: int


class DocumentChunkOut(BaseModel):
    """Extracted text chunk with pgvector embedding metadata (Sections 8 & 9)."""
    id: str
    document_id: str
    chunk_index: int
    page_number: int
    content: str
    token_count: int
    metadata_json: Optional[str] = None
    has_embedding: bool = True
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentChunksResponse(BaseModel):
    """Document chunks inspection response contract."""
    document_id: str
    document_title: str
    filename: str
    total_chunks: int
    chunks: List[DocumentChunkOut]


class DocumentInsightOut(BaseModel):
    """Executive AI summary and instant one-click prompt suggestions."""
    document_id: str
    title: str
    filename: str
    total_pages: int
    total_chunks: int
    executive_summary: List[str]
    suggested_questions: List[str]
    key_topics: List[str]
    reading_time_minutes: int
    sentiment: str
    status: str


class SynthesisExportRequest(BaseModel):
    """Multi-document strategic intelligence synthesis export request contract."""
    document_ids: List[str]
    title: Optional[str] = "Multi-Document Intelligence Synthesis Dossier"
    synthesis_text: Optional[str] = None
    format: str = "pdf"  # "pdf", "markdown", or "slides"


class SynthesisEmailRequest(BaseModel):
    """Multi-document strategic intelligence synthesis email dispatch request."""
    document_ids: List[str]
    recipients: List[EmailStr]
    title: Optional[str] = "Multi-Document Intelligence Synthesis Dossier"
    synthesis_text: Optional[str] = None
    notes: Optional[str] = None


class SynthesisEmailResponse(BaseModel):
    """Multi-document strategic intelligence synthesis email dispatch response."""
    success: bool
    message: str
    recipients_count: int
    recipients: List[str]
    filename: str
    dossier_title: str
    audit_event_id: Optional[str] = None


class BenchmarkProbeResult(BaseModel):
    """Result of an individual probe test in the RAG Triad benchmark suite."""
    probe_id: str
    category: str
    question: str
    answer: str
    groundedness_score: float
    context_relevance_score: float
    answer_relevance_score: float
    composite_probe_score: float
    hallucination_risk: str
    source_chunk_index: int
    source_page: int
    latency_ms: int
    similarity_score: float


class DocumentBenchmarkResponse(BaseModel):
    """Automated RAG Triad and hallucination benchmark report for an ingested document."""
    document_id: str
    document_title: str
    document_filename: str
    document_checksum: str
    total_chunks: int
    probes_executed: int
    composite_score: float
    average_groundedness: float
    average_context_relevance: float
    average_answer_relevance: float
    grade: str
    hallucination_verdict: str
    execution_time_ms: int
    timestamp: str
    probes: List[BenchmarkProbeResult]
    compliance_attestation: str

