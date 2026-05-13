"""
Utility helper functions for the RAG AI Agent backend.

Contains shared utility functions used across multiple modules.
"""

import re
import os


def clean_text(text: str) -> str:
    """
    Clean extracted text from PDF documents.
    
    Removes excessive whitespace, special characters,
    and normalizes the text for better chunking and retrieval.
    
    Args:
        text: Raw text extracted from a PDF page.
        
    Returns:
        Cleaned and normalized text string.
    """
    # Replace multiple newlines with a single newline
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Replace multiple spaces with a single space
    text = re.sub(r' {2,}', ' ', text)
    
    # Remove non-printable characters (keep newlines and tabs)
    text = re.sub(r'[^\S\n\t]+', ' ', text)
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    return text


def ensure_directory(path: str) -> str:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Directory path to create.
        
    Returns:
        The absolute path to the directory.
    """
    os.makedirs(path, exist_ok=True)
    return os.path.abspath(path)


def format_file_size(size_bytes: int) -> str:
    """
    Format a file size in bytes to a human-readable string.
    
    Args:
        size_bytes: File size in bytes.
        
    Returns:
        Human-readable file size string (e.g., "2.5 MB").
    """
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    else:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
