from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.core.notifications import notification_bus
from app.db.models.document import Document
from app.db.models.rag_drift import RAGBenchmarkBaseline
from app.services.audit_service import AuditService
from app.services.document_service import benchmark_document_rag
from app.services.webhook_service import WebhookService


class RAGDriftService:
    """Manages pinned RAG Triad baselines and regression/drift alerting."""

    @staticmethod
    def _serialize_baseline(
        baseline: RAGBenchmarkBaseline,
        doc: Optional[Document],
    ) -> Dict[str, Any]:
        return {
            "id": baseline.id,
            "organization_id": baseline.organization_id,
            "document_id": baseline.document_id,
            "document_title": (doc.title or doc.filename) if doc else "Document",
            "document_filename": doc.filename if doc else "",
            "baseline_composite_score": baseline.baseline_composite_score,
            "baseline_groundedness": baseline.baseline_groundedness,
            "baseline_grade": baseline.baseline_grade,
            "latest_composite_score": baseline.latest_composite_score,
            "latest_groundedness": baseline.latest_groundedness,
            "latest_grade": baseline.latest_grade,
            "drift_threshold": baseline.drift_threshold,
            "drift_delta": baseline.drift_delta,
            "status": baseline.status,
            "last_checked_at": (
                baseline.last_checked_at.isoformat() if baseline.last_checked_at else None
            ),
            "created_by": baseline.created_by,
        }

    @staticmethod
    def pin_baseline(
        document_id: str,
        organization_id: str,
        db: Session,
        drift_threshold: float = 0.05,
        user_email: str = "system",
        user_id: str = "system",
    ) -> Dict[str, Any]:
        bench = benchmark_document_rag(
            document_id=document_id,
            organization_id=organization_id,
            db=db,
            user_email=user_email,
            user_id=user_id,
            record_audit=False,
        )
        now = datetime.now(timezone.utc)
        clamped_threshold = max(0.01, min(0.5, float(drift_threshold)))

        baseline = (
            db.query(RAGBenchmarkBaseline)
            .filter(
                RAGBenchmarkBaseline.document_id == document_id,
                RAGBenchmarkBaseline.organization_id == organization_id,
            )
            .first()
        )
        if not baseline:
            baseline = RAGBenchmarkBaseline(
                organization_id=organization_id,
                document_id=document_id,
                baseline_composite_score=bench["composite_score"],
                baseline_groundedness=bench["average_groundedness"],
                baseline_grade=bench["grade"],
                latest_composite_score=bench["composite_score"],
                latest_groundedness=bench["average_groundedness"],
                latest_grade=bench["grade"],
                drift_threshold=clamped_threshold,
                drift_delta=0.0,
                status="healthy",
                last_checked_at=now,
                created_by=user_email,
            )
            db.add(baseline)
        else:
            baseline.baseline_composite_score = bench["composite_score"]
            baseline.baseline_groundedness = bench["average_groundedness"]
            baseline.baseline_grade = bench["grade"]
            baseline.latest_composite_score = bench["composite_score"]
            baseline.latest_groundedness = bench["average_groundedness"]
            baseline.latest_grade = bench["grade"]
            baseline.drift_threshold = clamped_threshold
            baseline.drift_delta = 0.0
            baseline.status = "healthy"
            baseline.last_checked_at = now
            baseline.created_by = user_email

        db.commit()
        db.refresh(baseline)

        AuditService.record_event(
            db=db,
            organization_id=organization_id,
            action="rag.baseline_pinned",
            actor_id=user_id,
            actor_email=user_email,
            resource_type="rag_drift_baseline",
            resource_id=baseline.id,
            severity="info",
            details={
                "document_id": document_id,
                "baseline_composite_score": baseline.baseline_composite_score,
                "drift_threshold": baseline.drift_threshold,
            },
        )

        doc = db.query(Document).filter(Document.id == document_id).first()
        return RAGDriftService._serialize_baseline(baseline, doc)

    @staticmethod
    def list_baselines(organization_id: str, db: Session) -> List[Dict[str, Any]]:
        baselines = (
            db.query(RAGBenchmarkBaseline)
            .filter(RAGBenchmarkBaseline.organization_id == organization_id)
            .order_by(RAGBenchmarkBaseline.updated_at.desc())
            .all()
        )
        if not baselines:
            return []
        doc_ids = [b.document_id for b in baselines]
        docs = db.query(Document).filter(Document.id.in_(doc_ids)).all()
        doc_map = {d.id: d for d in docs}
        return [
            RAGDriftService._serialize_baseline(b, doc_map.get(b.document_id))
            for b in baselines
        ]

    @staticmethod
    def run_drift_check(
        organization_id: str,
        db: Session,
        document_id: Optional[str] = None,
        user_email: str = "scheduler@bytherix.com",
        user_id: str = "system",
    ) -> Dict[str, Any]:
        query = db.query(RAGBenchmarkBaseline).filter(
            RAGBenchmarkBaseline.organization_id == organization_id
        )
        if document_id:
            query = query.filter(RAGBenchmarkBaseline.document_id == document_id)
        baselines = query.all()

        now = datetime.now(timezone.utc)
        alerts_triggered = 0
        results: List[Dict[str, Any]] = []

        for b in baselines:
            doc = (
                db.query(Document)
                .filter(Document.id == b.document_id, Document.status != "deleting")
                .first()
            )
            if not doc:
                continue

            bench = benchmark_document_rag(
                document_id=b.document_id,
                organization_id=organization_id,
                db=db,
                user_email=user_email,
                user_id=user_id,
                record_audit=False,
            )
            latest_score = bench["composite_score"]
            delta = round(latest_score - b.baseline_composite_score, 3)
            drifted = delta <= -b.drift_threshold

            b.latest_composite_score = latest_score
            b.latest_groundedness = bench["average_groundedness"]
            b.latest_grade = bench["grade"]
            b.drift_delta = delta
            b.status = "drift_detected" if drifted else "healthy"
            b.last_checked_at = now

            if drifted:
                alerts_triggered += 1
                doc_title = doc.title or doc.filename
                AuditService.record_event(
                    db=db,
                    organization_id=organization_id,
                    action="rag.drift_detected",
                    actor_id=user_id,
                    actor_email=user_email,
                    resource_type="rag_drift_baseline",
                    resource_id=b.id,
                    severity="warning",
                    details={
                        "document_id": b.document_id,
                        "document_title": doc_title,
                        "baseline_score": b.baseline_composite_score,
                        "latest_score": latest_score,
                        "drift_delta": delta,
                        "drift_threshold": b.drift_threshold,
                    },
                )
                notification_bus.publish(
                    organization_id=organization_id,
                    event_data={
                        "type": "rag_drift_alert",
                        "document_id": b.document_id,
                        "title": "RAG Grounding Drift Detected",
                        "message": (
                            f"'{doc_title}' composite score dropped by "
                            f"{abs(round(delta * 100, 1))}% (below baseline)."
                        ),
                    },
                )
                try:
                    WebhookService.dispatch_event(
                        db=db,
                        organization_id=organization_id,
                        event_type="rag.drift_detected",
                        payload_data={
                            "document_id": b.document_id,
                            "document_title": doc_title,
                            "baseline_composite_score": b.baseline_composite_score,
                            "latest_composite_score": latest_score,
                            "drift_delta": delta,
                        },
                    )
                except Exception:
                    pass

            results.append(RAGDriftService._serialize_baseline(b, doc))

        db.commit()

        return {
            "organization_id": organization_id,
            "checked_count": len(results),
            "alerts_triggered": alerts_triggered,
            "checked_at": now.isoformat(),
            "results": results,
        }
