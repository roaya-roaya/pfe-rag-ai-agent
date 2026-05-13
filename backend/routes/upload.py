"""
Upload Route — Handles PDF file uploads.

Endpoint: POST /upload
Accepts: Multipart form data with a PDF file
Returns: Processing status and document metadata

Flow:
1. Validate the uploaded file (type, size)
2. Save to disk
3. Process through PDF pipeline (extract, chunk, embed)
4. Store in ChromaDB
5. Return success with stats
"""

import os
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException

from config import settings
from processing.pdf_processor import pdf_processor
from vectorstore.chroma_store import chroma_store
from utils.helpers import ensure_directory, format_file_size


# Create the router for upload endpoints
router = APIRouter(tags=["Upload"])


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload and process a PDF document.
    
    The uploaded PDF goes through the following pipeline:
    1. File validation (must be .pdf, max 50MB)
    2. Saved to the uploads/ directory
    3. Text extraction using PyPDFLoader
    4. Text cleaning and chunking
    5. Embedding generation and ChromaDB storage
    
    Args:
        file: The uploaded PDF file (multipart/form-data).
        
    Returns:
        JSON with processing status and document statistics.
        
    Raises:
        HTTPException 400: If the file is not a PDF or is too large.
        HTTPException 500: If processing fails.
    """
    # --- Step 1: Validate file type ---
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are accepted. Please upload a .pdf file."
        )
    
    # --- Step 2: Validate file size ---
    # Read file content to check size
    content = await file.read()
    file_size = len(content)
    max_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024  # Convert MB to bytes
    
    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({format_file_size(file_size)}). "
                   f"Maximum allowed: {settings.MAX_FILE_SIZE_MB}MB."
        )
    
    # --- Step 3: Save file to disk ---
    upload_dir = ensure_directory(settings.UPLOAD_DIR)
    file_path = os.path.join(upload_dir, file.filename)
    
    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to save file: {str(e)}"
        )
    
    # --- Step 4: Process the PDF ---
    try:
        chunks = await pdf_processor.process_pdf(
            file_path=file_path,
            original_filename=file.filename
        )
    except ValueError as e:
        # Clean up the saved file on error
        os.remove(file_path)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        os.remove(file_path)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process PDF: {str(e)}"
        )
    
    # --- Step 5: Store in ChromaDB ---
    try:
        num_stored = chroma_store.add_documents(chunks)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to store document embeddings: {str(e)}"
        )
    
    # --- Step 6: Return success response ---
    stats = pdf_processor.get_processing_stats(chunks, file.filename)
    
    return {
        "status": "success",
        "message": f"Successfully processed '{file.filename}'",
        "document": {
            **stats,
            "file_size": format_file_size(file_size)
        }
    }
