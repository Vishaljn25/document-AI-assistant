# Document AI system– AI-Powered Document Intelligence Assistant

An AI-powered document intelligence application that allows users to upload PDF documents, ask questions about their contents, and receive context-aware answers using Retrieval-Augmented Generation (RAG).

DocuMind AI combines semantic search, vector embeddings and a locally hosted Large Language Model (LLM) to provide an interactive document question-answering experience.

## Features

- **PDF Upload:** Upload PDF documents through a web interface.
- **Text Extraction:** Extract text and page information using PyMuPDF.
- **Text Chunking:** Divide extracted document text into smaller chunks for efficient retrieval.
- **Vector Embeddings:** Convert document chunks into numerical representations using Sentence Transformers.
- **Semantic Search:** Retrieve relevant document chunks using PostgreSQL and pgvector.
- **AI Question Answering:** Generate answers using a locally hosted Ollama model.
- **Source References:** Return document filenames and page numbers to help users identify supporting information.
- **REST API:** Communicate between the frontend and backend using FastAPI.
-**PDF Viewer:**DocuMind AI includes an integrated PDF viewer powered by Mozilla PDF.js, allowing users to view uploaded PDF documents directly within the application.


## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| PDF Processing | PyMuPDF |
| Text Embeddings | Sentence Transformers |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | PostgreSQL |
| Vector Search | pgvector |
| Large Language Model | Ollama |
| AI Model | Qwen 2.5 3B |
| Testing | Pytest |

## System Architecture

The application follows a Retrieval-Augmented Generation (RAG) architecture.

### Document Processing Workflow

1. User uploads a PDF document.
2. FastAPI receives and validates the uploaded file.
3. PyMuPDF extracts text from the PDF.
4. The extracted text is divided into smaller chunks.
5. Sentence Transformers generates embeddings for each chunk.
6. PostgreSQL stores the document information, text chunks and embeddings.

### Question Answering Workflow

1. User submits a question through the frontend.
2. The question is converted into a vector embedding.
3. PostgreSQL performs similarity searches using pgvector.
4. The most relevant document chunks are retrieved.
5. Retrieved information is provided to the Ollama language model as context.
6. The model generates an answer based on the retrieved document information.
7. The frontend displays the answer and its source references.

## Project Structure

```text
document-intelligence/
│
├── backend/
│   ├── database/
│   │   └── db.py
│   │
│   ├── models/
│   │   └── schemas.py
│   │
│   ├── services/
│   │   ├── pdf_extractor.py
│   │   ├── text_splitter.py
│   │   ├── embedding.py
│   │   ├── document_store.py
│   │   ├── retriever.py
│   │   └── ai_generator.py
│   │
│   └── main.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── tests/
│
├── uploads/
│
├── test_database.py
├── test_document_store.py
├── test_retriever.py
├── test_rag.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

Before running the application, install the following:

- Python 3.10 or later
- PostgreSQL
- pgvector PostgreSQL extension
- Ollama
- Git

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/document-intelligence.git

cd document-intelligence
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE document_ai;
```

Connect to the database and enable pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Create the document tables:

```sql
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    filename TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE document_chunks (
    id SERIAL PRIMARY KEY,
    document_id INTEGER
        REFERENCES documents(id)
        ON DELETE CASCADE,
    page_number INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding VECTOR(384)
);
```

### 5. Configure Environment Variables

Create a `.env` file in the project root.

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/document_ai

OLLAMA_MODEL=qwen2.5:3b

OLLAMA_BASE_URL=http://localhost:11434/v1
```

Replace `YOUR_PASSWORD` with your PostgreSQL password.

**Important:** Never commit your `.env` file or expose your database credentials publicly.

### 6. Configure Ollama

Install Ollama from:

https://ollama.com/

Download the Qwen 2.5 3B model:

```bash
ollama pull qwen2.5:3b
```

Run the model:

```bash
ollama run qwen2.5:3b
```

Ollama provides a locally hosted model that the backend communicates with through its OpenAI-compatible API.

## Running the Application

### 1. Start the Backend

From the project root, activate your virtual environment and run:

```bash
uvicorn backend.main:app --reload
```

The FastAPI server should be available at:

```text
http://127.0.0.1:8000
```

### 2. Access the API Documentation

FastAPI provides interactive API documentation through Swagger UI.

Open:

http://127.0.0.1:8000/docs

Available endpoints include:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend status |
| POST | `/upload` | Upload and process a PDF |
| POST | `/ask` | Ask questions about uploaded documents |

### 3. Start the Frontend

Open the `frontend` folder using Visual Studio Code.

Use the Live Server extension to launch:

```text
frontend/index.html
```

The frontend communicates with the FastAPI backend to upload documents and submit questions.

Make sure the backend and Ollama are running before testing the complete application.

## Testing

The project uses Pytest to test individual components and the RAG pipeline.

Run all tests:

```bash
pytest -v
```

Run individual tests:

```bash
pytest -v test_database.py

pytest -v test_document_store.py

pytest -v test_retriever.py

pytest -v test_rag.py
```

The tests cover:

- PostgreSQL database connectivity.
- Document and chunk storage.
- Retrieval of relevant document chunks.
- AI answer generation using retrieved context.

**Note:** Database and RAG integration tests require a configured PostgreSQL database containing suitable test documents. RAG tests also require Ollama and the configured model to be available.

## Current Development Status

| Feature | Status |
|---|---|
| FastAPI backend | Implemented |
| PDF text extraction | Implemented |
| Text chunking | Implemented |
| Embedding generation | Implemented |
| PostgreSQL integration | Implemented |
| Vector similarity retrieval | Implemented |
| Ollama integration | Implemented |
| PDF upload endpoint | Implemented |
| Question-answering endpoint | Implemented |
| Frontend dashboard | Initial implementation |
| PDF.js document preview | Implemented |
| Dynamic document sidebar | Planned |
| Clickable source references | Planned |
| Persistent chat history | Planned |

## Future Improvements

- Integrate PDF.js for in-browser PDF viewing.
- Add document management and document selection.
- Implement clickable source citations that navigate to the relevant PDF page.
- Store and retrieve conversation history using PostgreSQL.
- Improve error handling and document validation.
- Add automated testing and improve test isolation.
- Containerise the application using Docker.

## Security Considerations

- Database credentials are stored in environment variables.
- Uploaded files are restricted to PDF extensions and validated by the backend.
- Upload size is limited to 20 MB.
- Document content is treated as data rather than trusted instructions during AI generation.
- Local Ollama inference avoids sending document content to an external LLM API by default.

Additional production security measures, including authentication, access control and stricter CORS configuration, should be implemented before public deployment.

## License

This project is licensed under the MIT License.
See the [LICENSE](License) file for details.
