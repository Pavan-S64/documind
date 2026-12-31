from ai_engine.pdf_loader import extract_pages
from .models import Document

def index_document(document: Document) -> bool:
    document.status = Document.Status.PROCESSING
    document.save(update_fields=["status"])

    try:
        try:
            from ai_engine.pipeline import ingest_pdf

            total_pages = ingest_pdf(
                pdf_path=document.file.path,
                document_id=document.pk,
                user_id=document.user_id,
                title=document.title,
            )
        except ImportError:
            # Member 1 ka pipeline abhi nahi aaya,
            # tab tak sirf PDF padh ke page gin lo
            pages = extract_pages(document.file.path)
            full_text = "".join(page["text"] for page in pages)
            if not full_text.strip():
                raise ValueError("PDF me koi text nahi mila")
            total_pages = len(pages)

        document.total_pages = total_pages
        document.status = Document.Status.INDEXED
        document.save(update_fields=["status", "total_pages"])
        return True

    except Exception:
        document.status = Document.Status.FAILED
        document.save(update_fields=["status"])
        return False
    
    
    
def delete_document_data(document: Document) -> None:
    """Partner ke vectors delete karo, agar pipeline ready hai to."""
    try:
        from ai_engine.pipeline import delete_document_vectors
    except ImportError:
        return

    try:
        delete_document_vectors(document_id=document.pk)
    except Exception:
        pass