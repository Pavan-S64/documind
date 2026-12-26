def ask_documents(user, question: str) -> dict:
    """
    Hook for Member 1's ai_engine RAG query function.
    Expected return format:
        {
            "answer": str,
            "sources": [{"title": str, "page": int}, ...]
        }
    """
    try:
        # TODO: Replace with Member 1's RAG query call, e.g.:
        # from ai_engine.pipeline import query_knowledge_base
        # return query_knowledge_base(user_id=user.pk, question=question)
        return {
            "answer": (
                "AI engine is not connected yet. Once Member 1 shares the RAG "
                "function, answers with PDF page citations will appear here."
            ),
            "sources": [],
        }
    except Exception as exc:
        return {
            "answer": f"Could not generate an answer right now: {exc}",
            "sources": [],
        }