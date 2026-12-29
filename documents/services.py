from ai_engine.pdf_loader import extract_pages
from .models import Document

def index_document(document: Document) -> bool:
    document.status = Document.Status.PROCESSING
    document.save(update_fields=["status"])

    try:
        pages = extract_pages(document.file.path)

        # Saare pages ka text jodo, check karo kuch hai bhi ya nahi
        full_text = "".join(page["text"] for page in pages)
        if not full_text.strip():
            raise ValueError("PDF me koi text nahi mila")

        document.total_pages = len(pages)
        document.status = Document.Status.INDEXED
        document.save(update_fields=["status", "total_pages"])
        return True

    except Exception:
        document.status = Document.Status.FAILED
        document.save(update_fields=["status"])
        return False