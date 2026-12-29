import os
from langchain_huggingface import HuggingFaceEmbeddings

def get_embedding_model():
    """
    Initializes Hugging Face embeddings using local cache directory
    to prevent Windows path resolution issues.
    """
    model_name = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Store Hugging Face cache inside project directory
    cache_folder = os.path.join(os.getcwd(), ".hf_cache")
    
    embeddings = HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
        cache_folder=cache_folder
    )
    return embeddings

if __name__ == "__main__":
    embed_fn = get_embedding_model()
    test_vec = embed_fn.embed_query("DocuMind embedding test")
    print(f"[SUCCESS] Embeddings initialized successfully. Vector size: {len(test_vec)}")