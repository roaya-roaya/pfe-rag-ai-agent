"""
Chat Route — Handles chat messages.

Endpoint: POST /chat
Accepts: JSON with message and optional conversation history
Returns: AI response with sources (if RAG) and workflow info

This route delegates to the AI Agent which intelligently
decides between RAG and general chat workflows.
"""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from agent.graph_agent import ai_agent


# Create the router for chat endpoints
router = APIRouter(tags=["Chat"])


# ============================================
# Request/Response Models
# ============================================

class ChatMessage(BaseModel):
    """Schema for a single message in conversation history."""
    role: str = Field(..., description="Message role: 'user' or 'assistant'")
    content: str = Field(..., description="Message content text")


class ChatRequest(BaseModel):
    """
    Schema for the chat request body.
    
    Example:
    {
        "message": "What technologies are mentioned in the document?",
        "conversation_history": [
            {"role": "user", "content": "Hello"},
            {"role": "assistant", "content": "Hi! How can I help?"}
        ]
    }
    """
    message: str = Field(
        ..., 
        min_length=1, 
        max_length=5000,
        description="The user's message/question"
    )
    conversation_history: Optional[List[ChatMessage]] = Field(
        default=[],
        description="Previous messages in the conversation"
    )


class SourceInfo(BaseModel):
    """Schema for a document source citation."""
    filename: str
    page: int
    score: float
    chunk_preview: str


class ChatResponse(BaseModel):
    """
    Schema for the chat response body.
    
    Contains the AI's answer, any document sources used,
    the workflow that was selected, and routing reasoning.
    """
    answer: str = Field(..., description="The AI's response")
    sources: List[dict] = Field(default=[], description="Document sources used")
    workflow: str = Field(..., description="Workflow used: 'rag' or 'chat'")
    route_reasoning: str = Field(default="", description="Why this route was chosen")


# ============================================
# Chat Endpoint
# ============================================

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Process a chat message through the AI Agent.
    
    The AI Agent will:
    1. Analyze the question to determine intent
    2. Route to RAG (document search) or general chat
    3. Generate a contextual response
    4. Return the response with metadata
    
    Args:
        request: ChatRequest with message and optional history.
        
    Returns:
        ChatResponse with answer, sources, and workflow info.
        
    Raises:
        HTTPException 500: If the agent fails to process the message.
    """
    try:
        # Convert Pydantic models to dicts for the agent
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in (request.conversation_history or [])
        ]
        
        # Process through the AI Agent
        result = await ai_agent.process_message(
            question=request.message,
            conversation_history=history
        )
        
        return ChatResponse(
            answer=result["answer"],
            sources=result.get("sources", []),
            workflow=result["workflow"],
            route_reasoning=result.get("route_reasoning", "")
        )
        
    except Exception as e:
        print(f"❌ Chat error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process message: {str(e)}"
        )
