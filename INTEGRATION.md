# DocuMind Integration Contract

Member 2 (Django) and Member 1 (AI) connect through 3 functions.
Member 1 must create these functions inside `ai_engine/`.
Member 2 will only call them, not change their inside code.

## 1. Index a PDF (called after upload)

Function: `ingest_pdf(pdf_path, document_id, user_id, title)`

Input:
- pdf_path: full path of uploaded PDF, example "media/pdfs/Django_syllabus.pdf"
- document_id: Document model id (int)
- user_id: owner user id (int)
- title: document title (str)

Output:
- total_pages (int)

Work inside: extract text, chunk, embed, store in ChromaDB
with metadata {document_id, user_id, title, page}.

## 2. Ask a question (called from chat)

Function: `query_knowledge_base(user_id, question)`

Input:
- user_id: owner user id (int)
- question: user question (str)

Output (dict):
{
    "answer": "answer text",
    "sources": [
        {"title": "Django Syllabus", "page": 3}
    ]
}

Rules:
- Search only chunks where metadata user_id matches.
- Answer only from retrieved chunks.
- If nothing relevant, answer must say information is not
  available in uploaded documents, and sources = [].

## 3. Delete a document's vectors (called on delete)

Function: `delete_document_vectors(document_id)`

Input:
- document_id: Document model id (int)

Output:
- True if deleted

## Already ready for Member 1

- ai_engine/pdf_loader.py -> extract_pages(pdf_path)
  returns [{"page": 1, "text": "..."}]
- ai_engine/chunker.py -> chunk_pages(pages)
  returns [{"page": 1, "text": "..."}]