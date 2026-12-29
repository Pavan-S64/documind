import os
import torch  # Load torch DLLs first on Windows before other C++ libs
from typing import Dict, List
from dotenv import load_dotenv
from ai_engine.retriever import retrieve_context
from ai_engine.prompts import get_rag_prompt
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "models/gemini-3.5-flash-lite")


def get_llm() -> ChatGoogleGenerativeAI:
    """
    Initializes the Google Gemini chat model using environment variables.
    """
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY is missing in your .env file.")

    return ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=api_key,
    )


def format_context(docs: list) -> str:
    """
    Formats retrieved LangChain Document objects into a readable context string
    with source and page metadata for the LLM.
    """
    formatted_parts = []
    for doc in docs:
        source = doc.metadata.get("source", "unknown.pdf")
        page = doc.metadata.get("page_number", doc.metadata.get("page", "?"))
        formatted_parts.append(
            f"\n{doc.page_content}"
        )
    return "\n\n---\n\n".join(formatted_parts)

def extract_citations(docs: list) -> List[Dict]:
    """
    Builds a deduplicated list of source citations for the UI.
    """
    seen = set()
    citations: List[Dict] = []

    for doc in docs:
        source = doc.metadata.get("source", "unknown.pdf")
        page = doc.metadata.get("page_number", doc.metadata.get("page", "?"))
        key = (source, page)
        if key not in seen:
            seen.add(key)
            citations.append(
                {
                    "source": source,
                    "page_number": page,
                    "snippet": doc.page_content[:200].replace("\n", " "),
                }
            )
    return citations


def ask_documind(user_id: int, question: str, k: int = 4) -> Dict:
    """
    End-to-end RAG pipeline for answering a user's question strictly from
    their own uploaded documents.
    """
    if not question or not question.strip():
        return {
            "answer": "Please enter a valid question.",
            "sources": [],
            "found": False,
        }

    # 1. Retrieve user-isolated document chunks
    docs = retrieve_context(user_id=user_id, query=question, k=k)
    if not docs:
        return {
            "answer": "I could not find this information in your uploaded documents.",
            "sources": [],
            "found": False,
        }

    # 2. Build prompt with retrieved context
    context_str = format_context(docs)
    prompt = get_rag_prompt()
    llm = get_llm()
    chain = prompt | llm

    # 3. Call Gemini and extract plain text answer
    try:
        response = chain.invoke({"context": context_str, "question": question})
        content = response.content

        if isinstance(content, list):
            answer_text = "".join(
                part.get("text", "") if isinstance(part, dict) else str(part)
                for part in content
            ).strip()
        else:
            answer_text = str(content).strip()

        return {
            "answer": answer_text,
            "sources": extract_citations(docs),
            "found": True,
        }
    except Exception as e:
        print(f"[ERROR] RAG chain failed: {e}")
        return {
            "answer": "Sorry, I encountered an error while generating the answer. Please try again.",
            "sources": [],
            "found": False,
        }


if __name__ == "__main__":
    print("[READY] DocuMind RAG interactive test. Type 'exit' to quit.\n")
    while True:
        user_q = input("You: ").strip()
        if user_q.lower() in ("exit", "quit"):
            break
        if not user_q:
            continue

        result = ask_documind(user_id=1, question=user_q, k=4)
        print("\nDocuMind:", result["answer"])
        if result["sources"]:
            print("Sources:")
            for src in result["sources"]:
                print(f"  - {src['source']} (Page {src['page_number']})")
        print("-" * 50)