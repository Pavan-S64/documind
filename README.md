# DocuMind

DocuMind is an AI-powered PDF knowledge search system. Upload your
PDFs and ask questions in plain language. The system answers only
from your uploaded documents and shows the PDF name and page number
the answer came from.

## Features

- User registration and login
- Upload PDF documents with page count and indexing status
- Duplicate upload protection
- Search documents by name
- View and delete uploaded PDFs
- Chat interface with separate chat sessions
- Answers grounded in uploaded PDFs with source citations
- Each user can only access their own documents

## Tech Stack

- **Backend:** Python, Django
- **Database:** SQLite
- **Frontend:** Django Templates, Bootstrap 5
- **PDF Processing:** PyMuPDF
- **AI / RAG:** LangChain, ChromaDB, Gemini API
- **Embeddings:** Gemini Embeddings

## How It Works

1. User uploads a PDF.
2. Text is extracted page by page using PyMuPDF.
3. Text is split into small chunks with overlap.
4. Each chunk is converted into an embedding (vector).
5. Vectors are stored in ChromaDB with metadata
   (document id, user id, title, page number).
6. When the user asks a question, the most similar chunks
   are retrieved.
7. The LLM generates an answer using only those chunks,
   along with source citations.

## Project Structure

```
DocuMind/
|-- config/          # Django settings and main URLs
|-- documents/       # Upload, list, search, delete PDFs
|-- chat/            # Chat sessions and messages
|-- ai_engine/       # PDF loading, chunking, RAG pipeline
|-- templates/       # HTML pages
|-- INTEGRATION.md   # Contract between Django and AI modules
`-- manage.py
```

## Setup

```bash
git clone https://github.com/Pavan-S64/documind.git
cd documind
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a reference:

```
SECRET_KEY=your-django-secret-key
DEBUG=True
GEMINI_API_KEY=your-gemini-api-key
```

Then run:

```bash
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

