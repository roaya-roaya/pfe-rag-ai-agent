"""
Health Check Route — System status endpoint.

Endpoint: GET /health
Returns: API status, document count, and system info

Useful for monitoring and verifying the backend is running.
"""

from fastapi import APIRouter

from vectorstore.chroma_store import chroma_store


# Create the router for health endpoints
router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """
    Check the health status of the API.
    
    Returns:
        JSON with:
        - status: "healthy" if everything is working
        - documents: Number of indexed documents
        - total_chunks: Total number of document chunks in ChromaDB
        - documents_list: List of indexed documents with metadata
    """
    try:
        total_chunks = chroma_store.get_total_chunks()
        documents = chroma_store.get_document_list()
        
        return {
            "status": "healthy",
            "message": "RAG AI Agent API is running",
            "documents": len(documents),
            "total_chunks": total_chunks,
            "documents_list": documents
        }
    except Exception as e:
        return {
            "status": "degraded",
            "message": f"API is running but ChromaDB has issues: {str(e)}",
            "documents": 0,
            "total_chunks": 0,
            "documents_list": []
        }
