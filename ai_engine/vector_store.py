import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"

from typing import List, Dict
from langchain_chroma import Chroma
from ai_engine.embeddings import get_embedding_model

CHROMA_PATH = "./chroma_db"


def get_vector_store() -> Chroma:
    """
    Loads (or initializes) the persistent ChromaDB instance on disk.
    """
    embeddings = get_embedding_model()
    return Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings,
    )


def add_chunks_to_vector_store(chunks: List[Dict]) -> int:
    if not chunks:
        print("[WARNING] No chunks provided to store.")
        return 0

    texts = [chunk["text"] for chunk in chunks]
    metadatas = [chunk["metadata"] for chunk in chunks]

    vector_store = get_vector_store()
    vector_store.add_texts(texts=texts, metadatas=metadatas)

    print(f"[SUCCESS] Added {len(texts)} chunk(s) to ChromaDB at '{CHROMA_PATH}'.")
    return len(texts)


def delete_document_chunks(user_id: int, document_id: int) -> None:
    vector_store = get_vector_store()
    vector_store._collection.delete(
        where={
            "$and": [
                {"user_id": int(user_id)},
                {"document_id": int(document_id)},
            ]
        }
    )
    print(f"[INFO] Deleted chunks for user_id={user_id}, document_id={document_id}.")


if __name__ == "__main__":
    from ai_engine.pdf_loader import extract_pdf_pages
    from ai_engine.text_splitter import split_pages_into_chunks

    sample_pdf = "sample.pdf"
    if not os.path.exists(sample_pdf):
        print(f"[INFO] '{sample_pdf}' not found in DocuMind/.")
    else:
        try:
            # 1. Extract & chunk
            pages = extract_pdf_pages(sample_pdf)
            chunks = split_pages_into_chunks(pages, user_id=1, document_id=101)
            print(f"[INFO] Prepared {len(chunks)} chunks for storage.")

            # 2. Clean old test record so re-running doesn't duplicate chunks
            delete_document_chunks(user_id=1, document_id=101)

            # 3. Store chunks in ChromaDB
            add_chunks_to_vector_store(chunks)

            # 4. Semantic search test (strictly filtered by user_id=1)
            db = get_vector_store()
            query = "What is the main topic of this crop yield prediction review?"
            results = db.similarity_search(query=query, k=3, filter={"user_id": 1})

            print(f"\n[SUCCESS] Semantic Search Results for: '{query}'")
            for i, doc in enumerate(results, start=1):
                preview = doc.page_content[:150].replace("\n", " ")
                print(f"  {i}. Page {doc.metadata.get('page_number')} | {preview}...")
                print(f"     Metadata: {doc.metadata}")
        except Exception as e:
            print(f"[ERROR] vector_store test failed: {e}")