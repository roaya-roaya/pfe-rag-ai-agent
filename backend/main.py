"""
RAG AI Agent — FastAPI Application Entry Point.

This is the main file that starts the FastAPI server.
It configures:
- CORS middleware (for frontend communication)
- API routers (upload, chat, health)
- Error handling
- Startup configuration

To run the server:
    cd backend
    uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import settings
from routes import upload, chat, health


# ============================================
# Create FastAPI Application
# ============================================

app = FastAPI(
    title="RAG AI Agent ",
    description="Intelligent AI Agent with RAG capabilities for PDF document Q&A",
    version="1.0.0",
    docs_url="/docs",       # Swagger UI at /docs
    redoc_url="/redoc"      # ReDoc at /redoc
)


# ============================================
# CORS Middleware
# ============================================
# Allow the React frontend (localhost:5173) to communicate with the API

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",   # Vite dev server
        "http://localhost:3000",   # Alternative React port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],       # Allow all HTTP methods
    allow_headers=["*"],       # Allow all headers
)


# ============================================
# Global Error Handler
# ============================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch any unhandled exceptions and return a clean JSON error.
    
    This prevents the API from returning raw error pages
    and ensures the frontend always gets a structured response.
    """
    print(f" Unhandled error: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "detail": "An internal server error occurred. Please try again.",
            "error": str(exc)
        }
    )


# ============================================
# Register Routers
# ============================================
# Each router handles a specific group of endpoints

app.include_router(health.router, prefix="", tags=["Health"])
app.include_router(upload.router, prefix="", tags=["Upload"])
app.include_router(chat.router, prefix="", tags=["Chat"])


# ============================================
# Root Endpoint
# ============================================

@app.get("/")
async def root():
    """Root endpoint — basic API information."""
    return {
        "name": "RAG AI Agent API",
        "version": "1.0.0",
        "description": "Intelligent AI Agent with RAG capabilities",
        "endpoints": {
            "health": "GET /health",
            "upload": "POST /upload",
            "chat": "POST /chat",
            "docs": "GET /docs"
        }
    }


# ============================================
# Startup Event
# ============================================

@app.on_event("startup")
async def startup_event():
    """
    Run on server startup.
    
    Validates configuration and prints status.
    """
    print("=" * 50)
    print(" RAG AI Agent API Starting...")
    print(f" Model: {settings.MODEL_NAME}")
    print(f" ChromaDB: {settings.CHROMA_PERSIST_DIR}")
    print(f" Upload dir: {settings.UPLOAD_DIR}")
    
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "sk-your-api-key-here":
        print("  WARNING: OpenAI API key not configured!")
        print("   Set OPENAI_API_KEY in your .env file")
    else:
        print(" OpenAI API key configured")
    
    print("=" * 50)


# ============================================
# Run with: uvicorn main:app --reload --port 8000
# ============================================
