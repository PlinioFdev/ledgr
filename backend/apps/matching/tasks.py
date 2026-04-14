from celery import shared_task
from decimal import Decimal
import structlog

logger = structlog.get_logger()


@shared_task(bind=True, max_retries=3)
def run_matching_session(self, session_id: str):
    from apps.reconciliation.models import ReconciliationSession, MatchResult
    from apps.transactions.models import Transaction
    from apps.matching.pipeline import MatchingPipeline
    from apps.audit.service import emit

    logger.info("matching_started", session_id=session_id)

    try:
        session = ReconciliationSession.objects.get(id=session_id)
        session.status = ReconciliationSession.Status.PROCESSING
        session.save(update_fields=["status"])

        # Limpa matches anteriores para permitir re-processamento
        from apps.transactions.models import Transaction
        MatchResult.objects.filter(session=session).delete()
        Transaction.objects.filter(session=session).update(status=Transaction.Status.UNMATCHED)

        emit(
            organization=session.organization,
            event_type="SESSION_PROCESSING_STARTED",
            entity_type="ReconciliationSession",
            entity_id=session.id,
            payload={"session_name": session.name},
        )

        bank_txs = list(Transaction.objects.filter(session=session, side=Transaction.Side.BANK))
        book_txs = list(Transaction.objects.filter(session=session, side=Transaction.Side.BOOK))

        pipeline = MatchingPipeline()
        results = pipeline.run(bank_txs, book_txs)

        matched_count = 0
        for result in results:
            bank_tx = result["bank_tx"]
            book_tx = result["book_tx"]
            score = result["score"]
            auto = result["auto_approved"]

            if book_tx and score:
                match_status = (
                    MatchResult.Status.AUTO_MATCHED if auto
                    else MatchResult.Status.PENDING_REVIEW
                )
                tx_status = (
                    Transaction.Status.MATCHED if auto
                    else Transaction.Status.PENDING_REVIEW
                )
                match = MatchResult.objects.create(
                    session=session,
                    bank_tx=bank_tx,
                    book_tx=book_tx,
                    status=match_status,
                    confidence=min(score.total, Decimal("100")),
                    score_detail=score.breakdown,
                    matched_by=score.matcher,
                )
                bank_tx.status = tx_status
                bank_tx.save(update_fields=["status"])
                book_tx.status = tx_status
                book_tx.save(update_fields=["status"])

                emit(
                    organization=session.organization,
                    event_type="MATCH_AUTO_APPROVED" if auto else "MATCH_PENDING_REVIEW",
                    entity_type="MatchResult",
                    entity_id=match.id,
                    payload={
                        "confidence": str(score.total),
                        "matched_by": score.matcher,
                        "bank_tx_id": str(bank_tx.id),
                        "book_tx_id": str(book_tx.id),
                    },
                )
                if auto:
                    matched_count += 1
            else:
                bank_tx.status = Transaction.Status.UNMATCHED
                bank_tx.save(update_fields=["status"])

        session.status = ReconciliationSession.Status.REVIEW
        session.save(update_fields=["status"])

        emit(
            organization=session.organization,
            event_type="SESSION_REVIEW_READY",
            entity_type="ReconciliationSession",
            entity_id=session.id,
            payload={"matched": matched_count, "total": len(bank_txs)},
        )

        logger.info("matching_completed", session_id=session_id, matched=matched_count, total=len(bank_txs))
        return {"matched": matched_count, "total": len(bank_txs)}

    except Exception as exc:
        logger.error("matching_failed", session_id=session_id, error=str(exc))
        raise self.retry(exc=exc, countdown=10)


@shared_task
def retrain_org_models():
    logger.info("retrain_skipped", reason="ML not implemented yet")
