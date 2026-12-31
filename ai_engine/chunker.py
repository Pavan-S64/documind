from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_pages(pages, chunk_size=800, chunk_overlap=120):
    """Har page ke text ko chhote tukdo me kaato, page number saath rakho."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks = []
    for page in pages:
        pieces = splitter.split_text(page["text"])
        for piece in pieces:
            chunks.append({
                "page": page["page"],
                "text": piece,
            })

    return chunks