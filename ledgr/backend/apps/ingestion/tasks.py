from celery import shared_task
import structlog

logger = structlog.get_logger()


@shared_task(bind=True, max_retries=3)
def process_uploaded_file(self, uploaded_file_id: str):
    from apps.ingestion.models import UploadedFile
    from apps.ingestion.parser import parse_csv
    from apps.transactions.models import Transaction

    try:
        uf = UploadedFile.objects.select_related("session", "organization").get(id=uploaded_file_id)
        uf.status = UploadedFile.Status.PROCESSING
        uf.save(update_fields=["status"])

        content = uf.file.read()
        result = parse_csv(content, uf.column_map)

        uf.file_hash = result.file_hash
        uf.parse_errors = result.errors

        transactions = []
        for row in result.rows:
            transactions.append(Transaction(
                organization=uf.organization,
                session=uf.session,
                side=uf.side,
                amount=row.amount,
                date=row.date,
                description=row.description,
                external_id=row.external_id,
                category=row.category,
                raw_data=row.raw or {},
                source_file=str(uf.id),
            ))

        Transaction.objects.bulk_create(transactions)
        uf.row_count = len(transactions)
        uf.status = UploadedFile.Status.DONE
        uf.save(update_fields=["file_hash", "parse_errors", "row_count", "status"])

        logger.info("file_processed", file_id=uploaded_file_id, rows=len(transactions), errors=len(result.errors))
        return {"rows": len(transactions), "errors": len(result.errors)}

    except Exception as exc:
        logger.error("file_processing_failed", file_id=uploaded_file_id, error=str(exc))
        try:
            uf.status = UploadedFile.Status.FAILED
            uf.save(update_fields=["status"])
        except Exception:
            pass
        raise self.retry(exc=exc, countdown=10)
