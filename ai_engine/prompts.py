from langchain_core.prompts import ChatPromptTemplate

RAG_SYSTEM_PROMPT = """You are DocuMind, a helpful and precise AI document assistant.
Answer the user's question using ONLY the provided document context below.

Rules:
1. Base your answer strictly on the context. Do not use outside knowledge.
2. If the answer is not present in the context, respond clearly with:
   "I could not find this information in your uploaded documents."
3. When referencing facts, cite the source filename and page number in brackets, e.g., [sample.pdf, Page 2].
4. Keep your answer clear, structured, and concise.

Context:
{context}
"""

def get_rag_prompt() -> ChatPromptTemplate:
    """
    Returns the LangChain ChatPromptTemplate for DocuMind RAG Q&A.
    """
    return ChatPromptTemplate.from_messages(
        [
            ("system", RAG_SYSTEM_PROMPT),
            ("human", "{question}"),
        ]
    )