import os
from langchain_community.vectorstores import Chroma
from ai_engine.embeddings import get_embedding_model

CHROMA_PATH = "./chroma_db"

def initialize_vector_store(texts: list[str], metadatas: list[dict] = None):
    """
    Creates a persistent ChromaDB instance and adds initial documents.
    """
    embeddings = get_embedding_model()
    vector_store = Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas,
        persist_directory=CHROMA_PATH
    )
    return vector_store

def get_retriever(vector_store, k: int = 2):
    """
    Returns a retriever object configured for top-k similarity search.
    """
    return vector_store.as_retriever(search_kwargs={"k": k})

if __name__ == "__main__":
    # ChromaDB insertion & retrieval test
    sample_docs = [
        "DocuMind uses Retrieval-Augmented Generation to answer document queries.",
        "Django serves as the web application backend framework for user management."
    ]
    sample_meta = [{"page": 1, "source": "test.pdf"}, {"page": 2, "source": "test.pdf"}]

    db = initialize_vector_store(sample_docs, sample_meta)
    retriever = get_retriever(db, k=1)
    results = retriever.invoke("What does DocuMind use for answering queries?")
    
    print("\n[SUCCESS] ChromaDB Retrieval Test Output:")
    for doc in results:
        print(f"- Content: {doc.page_content}")
        print(f"  Metadata: {doc.metadata}")