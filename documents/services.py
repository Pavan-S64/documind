from .models import Document


def index_document(document: Document) -> bool:
    """
    Hook for Member 1's ai_engine indexing function.
    Replace the placeholder block with the real call once ready.
    """
    document.status = Document.Status.PROCESSING
    document.save(update_fields=["status"])

    try:
        # TODO: Replace with Member 1's ingestion call, e.g.:
        # from ai_engine.pipeline import ingest_pdf
        # total_pages = ingest_pdf(document.file.path, document_id=document.pk)
        # document.total_pages = total_pages

        document.status = Document.Status.INDEXED
        document.save(update_fields=["status", "total_pages"])
        return True
    except Exception:
        document.status = Document.Status.FAILED
        document.save(update_fields=["status"])
        return False