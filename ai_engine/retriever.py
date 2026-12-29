import os
os.environ["ANONYMIZED_TELEMETRY"] = "False"

from langchain_chroma import Chroma
from ai_engine.embeddings import get_embedding_model

CHROMA_PATH = "./chroma_db"
_vector_store = None  # Cache instance in memory so it only loads once


def get_user_vector_store():
    """
    Loads the persistent ChromaDB instance once and reuses it across queries.
    """
    global _vector_store
    if _vector_store is None:
        embeddings = get_embedding_model()
        _vector_store = Chroma(
            persist_directory=CHROMA_PATH,
            embedding_function=embeddings,
        )
    return _vector_store


def retrieve_context(user_id: int, query: str, k: int = 4) -> list:
    """
    Retrieves relevant document chunks, strictly filtered by user_id.
    """
    vector_store = get_user_vector_store()

    # SECURITY FILTER: Only match chunks owned by this specific user
    search_filter = {"user_id": int(user_id)}

    docs = vector_store.similarity_search(
        query=query,
        k=k,
        filter=search_filter,
    )
    return docs


if __name__ == "__main__":
    results = retrieve_context(user_id=1, query="crop yield prediction", k=3)
    print(f"[SUCCESS] Retrieved {len(results)} chunk(s) for user_id=1:")
    for i, doc in enumerate(results, start=1):
        preview = doc.page_content[:120].replace("\n", " ")
        print(f"  {i}. Page {doc.metadata.get('page_number')} | {preview}...")