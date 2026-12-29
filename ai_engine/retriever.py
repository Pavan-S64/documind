import os
from langchain_community.vectorstores import Chroma
from ai_engine.embeddings import get_embedding_model

CHROMA_PATH = "./chroma_db"

def get_user_vector_store():
    """
    Loads the persistent ChromaDB instance using our HuggingFace embedding model.
    """
    embeddings = get_embedding_model()
    vector_store = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings
    )
    return vector_store

def retrieve_context(user_id: int, query: str, k: int = 3) -> list:
    """
    Retrieves the top-k relevant document chunks for a specific query,
    strictly isolated by user_id.

    Args:
        user_id (int): The ID of the logged-in user.
        query (str): The search query or question.
        k (int): Number of relevant document chunks to return.

    Returns:
        list: A list of retrieved Document objects matching the user filter.
    """
    vector_store = get_user_vector_store()
    
    # Filter search strictly to chunks matching the user's ID
    search_filter = {"user_id": user_id}
    
    docs = vector_store.similarity_search(
        query=query,
        k=k,
        filter=search_filter
    )
    return docs

if __name__ == "__main__":
    # Internal module testing with metadata filtering
    from ai_engine.vector_store import initialize_vector_store
    
    print("[TEST] Setting up sample vector data with user metadata...")
    test_texts = [
        "User 1 document content: DocuMind handles AI PDF search safely.",
        "User 2 document content: Confidential user 2 financials."
    ]
    test_metadata = [
        {"user_id": 1, "source": "user1_doc.pdf", "page": 1},
        {"user_id": 2, "source": "user2_doc.pdf", "page": 1}
    ]
    
    # Seed test documents
    initialize_vector_store(test_texts, test_metadata)
    
    # Test User 1 query isolation
    print("\n[TEST] Querying for User 1 ('DocuMind'):")
    user1_results = retrieve_context(user_id=1, query="DocuMind search", k=2)
    for doc in user1_results:
        print(f"  - Found: {doc.page_content} | Metadata: {doc.metadata}")
        
    # Test User 2 isolation safety (User 1 shouldn't get User 2 results)
    print("\n[TEST] Querying for User 1 ('financials'):")
    user1_confidential_results = retrieve_context(user_id=1, query="financials", k=2)
    print(f"  - Results found for User 1 searching User 2 data: {len(user1_confidential_results)}")