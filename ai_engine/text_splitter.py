import re
from typing import List, Dict
from langchain_text_splitters import RecursiveCharacterTextSplitter


def clean_text(text: str) -> str:
    """
    Cleans raw extracted PDF text by normalizing whitespace and removing
    broken line-breaks while preserving paragraph structure.
    """
    if not text:
        return ""

    # Replace non-breaking spaces and normalize carriage returns
    text = text.replace("\xa0", " ").replace("\r\n", "\n").replace("\r", "\n")

    # Collapse multiple spaces/tabs on the same line into a single space
    text = re.sub(r"[ \t]+", " ", text)

    # Collapse 3 or more consecutive newlines into 2 (keep paragraph breaks)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def split_pages_into_chunks(
    pages: List[Dict],
    user_id: int,
    document_id: int = None,
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> List[Dict]:
    """
    Splits extracted page records into overlapping text chunks while preserving
    page-level and user-isolation metadata.

    Args:
        pages (List[Dict]): Output from ai_engine.pdf_loader.extract_pdf_pages().
        user_id (int): Authenticated user ID for ChromaDB isolation.
        document_id (int, optional): Django Document model ID for deletion/tracking.
        chunk_size (int): Maximum characters per chunk.
        chunk_overlap (int): Overlapping characters between adjacent chunks.

    Returns:
        List[Dict]: List of chunk dicts: {"text": str, "metadata": dict}
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    all_chunks: List[Dict] = []

    for page in pages:
        cleaned = clean_text(page.get("text", ""))
        if not cleaned:
            continue

        page_chunks = splitter.split_text(cleaned)
        for chunk_index, chunk_text in enumerate(page_chunks):
            metadata = {
                "user_id": int(user_id),
                "source": page.get("source", "unknown.pdf"),
                "page_number": int(page.get("page_number", 0)),
                "chunk_index": chunk_index,
                "extraction_method": page.get("extraction_method", "pymupdf"),
            }
            if document_id is not None:
                metadata["document_id"] = int(document_id)

            all_chunks.append({"text": chunk_text, "metadata": metadata})

    return all_chunks


if __name__ == "__main__":
    import os
    from ai_engine.pdf_loader import extract_pdf_pages

    sample_pdf = "sample.pdf"
    if not os.path.exists(sample_pdf):
        print(f"[INFO] '{sample_pdf}' not found in DocuMind/.")
    else:
        pages = extract_pdf_pages(sample_pdf)
        chunks = split_pages_into_chunks(pages, user_id=1, document_id=101)
        print(f"\n[SUCCESS] Created {len(chunks)} chunks from {len(pages)} page(s).")
        for i, ch in enumerate(chunks[:3]):
            preview = ch["text"][:120].replace("\n", " ")
            print(f"  - Chunk {i + 1}: {preview}...")
            print(f"    Metadata: {ch['metadata']}")