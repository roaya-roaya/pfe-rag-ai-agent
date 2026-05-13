"""
PDF Processing Module for the RAG AI Agent.

Handles the complete pipeline of:
1. Loading PDF files using PyPDFLoader
2. Cleaning extracted text
3. Splitting text into chunks using RecursiveCharacterTextSplitter
4. Preparing documents with metadata for vector storage

This module is the entry point for all PDF document processing.
"""

import os
import uuid
from typing import List, Dict, Any

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

from config import settings
from utils.helpers import clean_text, ensure_directory


class PDFProcessor:
    """
    Processes PDF files for the RAG pipeline.
    
    Extracts text from PDF files, cleans it, splits it into
    manageable chunks, and attaches metadata for traceability.
    """
    
    def __init__(self):
        """Initialize the PDF processor with chunking settings from config."""
        # The text splitter breaks documents into overlapping chunks
        # so that context is preserved across chunk boundaries
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,      # Max characters per chunk
            chunk_overlap=settings.CHUNK_OVERLAP, # Overlap between chunks
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]  # Split priority
        )
        
        # Ensure the upload directory exists
        self.upload_dir = ensure_directory(settings.UPLOAD_DIR)
    
    async def process_pdf(self, file_path: str, original_filename: str) -> List[Document]:
        """
        Process a single PDF file through the complete pipeline.
        
        Steps:
        1. Load PDF and extract text from each page
        2. Clean the extracted text
        3. Split into chunks with metadata
        
        Args:
            file_path: Path to the saved PDF file on disk.
            original_filename: Original name of the uploaded file.
            
        Returns:
            List of LangChain Document objects ready for embedding.
            
        Raises:
            ValueError: If the PDF contains no extractable text.
            FileNotFoundError: If the file doesn't exist.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"PDF file not found: {file_path}")
        
        # --- Step 1: Load PDF ---
        loader = PyPDFLoader(file_path)
        pages = loader.load()  # Returns one Document per page
        
        if not pages:
            raise ValueError(f"No content could be extracted from: {original_filename}")
        
        # --- Step 2: Clean text on each page ---
        cleaned_pages = []
        for page in pages:
            cleaned_content = clean_text(page.page_content)
            if cleaned_content:  # Skip empty pages
                page.page_content = cleaned_content
                cleaned_pages.append(page)
        
        if not cleaned_pages:
            raise ValueError(f"PDF contains no readable text: {original_filename}")
        
        # --- Step 3: Split into chunks with metadata ---
        all_chunks = []
        for page in cleaned_pages:
            # Get page number from PyPDFLoader metadata (0-indexed)
            page_number = page.metadata.get("page", 0) + 1  # Convert to 1-indexed
            
            # Split this page into chunks
            page_chunks = self.text_splitter.split_text(page.page_content)
            
            # Create Document objects with rich metadata
            for i, chunk_text in enumerate(page_chunks):
                chunk_id = str(uuid.uuid4())[:8]  # Short unique ID
                
                doc = Document(
                    page_content=chunk_text,
                    metadata={
                        "source": original_filename,
                        "page": page_number,
                        "chunk_id": chunk_id,
                        "chunk_index": i,
                        "total_chunks_in_page": len(page_chunks),
                    }
                )
                all_chunks.append(doc)
        
        print(f"✅ Processed '{original_filename}': {len(cleaned_pages)} pages → {len(all_chunks)} chunks")
        return all_chunks
    
    def get_processing_stats(self, chunks: List[Document], filename: str) -> Dict[str, Any]:
        """
        Generate statistics about the processed document.
        
        Args:
            chunks: List of processed document chunks.
            filename: Original filename.
            
        Returns:
            Dictionary with processing statistics.
        """
        pages = set(chunk.metadata.get("page", 0) for chunk in chunks)
        total_chars = sum(len(chunk.page_content) for chunk in chunks)
        
        return {
            "filename": filename,
            "total_pages": len(pages),
            "total_chunks": len(chunks),
            "total_characters": total_chars,
            "avg_chunk_size": total_chars // len(chunks) if chunks else 0,
            "status": "indexed"
        }


# Create a single instance to be used across the application
pdf_processor = PDFProcessor()
