def ask_documents(user, question: str) -> dict:
    """
    Contract: ai_engine.query_knowledge_base(user_id, question)
    must return {"answer": str, "sources": [{"title": str, "page": int}]}
    """
    try:
        from ai_engine.pipeline import query_knowledge_base
    except ImportError:
        return {
            "answer": (
                "AI engine is not connected yet. Once Member 1 shares the RAG "
                "function, answers with PDF page citations will appear here."
            ),
            "sources": [],
        }

    try:
        result = query_knowledge_base(user_id=user.pk, question=question)
        return {
            "answer": result.get("answer", ""),
            "sources": result.get("sources", []),
        }
    except Exception as exc:
        return {
            "answer": f"Could not generate an answer right now: {exc}",
            "sources": [],
        }