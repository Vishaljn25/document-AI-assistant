
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException

from backend.models.schemas import QuestionRequest
from backend.services.ai_generator import generate_answer
from backend.services.pdf_extractor import extract_pdf_text
from backend.services.retriever import retrieve_documents
from backend.services.text_splitter import split_text
from backend.services.embedding import generate_embeddings
from backend.services.document_store import store_document
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

# ==========================================
# 1. FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="Document Intelligence Assistant",
    description="AI-powered PDF question answering system",
    version="1.0.0"
)

from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development only
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# 2. UPLOAD DIRECTORY CONFIGURATION
# ==========================================

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


# ==========================================
# 3. HEALTH CHECK ENDPOINT
# ==========================================

@app.get("/health")
def health_check():

    return {
        "status": "online",
        "message": "Document Intelligence API is running"
    }


# ==========================================
# 4. PDF UPLOAD ENDPOINT
# ==========================================

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    # Check file extension
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    unique_filename = f"{uuid.uuid4()}.pdf"
    file_path = UPLOAD_DIR / unique_filename

    try:

        # Read uploaded file with size limit
        contents = await file.read(MAX_FILE_SIZE + 1)

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="The uploaded PDF is empty"
            )

        # Check file size
        if len(contents) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="PDF file must be smaller than 20 MB"
            )

        # Check PDF file signature
        if not contents.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid PDF"
            )

        # Save uploaded PDF
        file_path.write_bytes(contents)

        # 1. Extract text from PDF
        pages = extract_pdf_text(str(file_path))

        if not pages or not any(page["text"].strip() for page in pages):
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from this PDF"
            )

        # 2. Split extracted text into chunks
        chunks = split_text(pages)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No text chunks were generated"
            )

        # 3. Generate embeddings
        embedded_chunks = generate_embeddings(chunks)

        # 4. Store document and chunks in PostgreSQL
        document_id = store_document(
            file.filename,
            embedded_chunks
        )
         # Rename the saved PDF using its database document ID
        document_path = UPLOAD_DIR / f"{document_id}.pdf"

        file_path.rename(document_path)

        return {
            "message": "PDF processed successfully",
            "document_id": document_id,
            "filename": file.filename,
            "pages_extracted": len(pages),
            "chunks_created": len(embedded_chunks)
        }

    except HTTPException:
        raise

    except Exception as error:

        print(f"PDF processing error: {error}")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing the PDF"
        )

    finally:
        await file.close()



# ==========================================
# 5. PDF RETRIEVAL ENDPOINT
# ==========================================

@app.get("/documents/{document_id}/file")
def get_document_file(document_id: int):

    # Construct PDF path using document ID
    pdf_path = UPLOAD_DIR / f"{document_id}.pdf"

    # Check whether the PDF exists
    if not pdf_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document PDF not found"
        )

    # Return PDF to frontend
    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="document_{document_id}.pdf"'
        }
    )

@app.post("/ask")
def ask_question(request: QuestionRequest):

    # 1. Retrieve relevant document chunks
    retrieved_chunks = retrieve_documents(
        request.question,
        request.document_id
    )

    # 2. Generate an answer using Ollama
    result = generate_answer(
        request.question,
        retrieved_chunks
    )

    # 3. Return the answer and sources
    return {
        "question": request.question,
        "answer": result["answer"],
        "sources": result["sources"]
    }
