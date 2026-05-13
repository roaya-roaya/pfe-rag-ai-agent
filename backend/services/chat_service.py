"""
Chat Service Module for the RAG AI Agent.

Handles general conversational interactions that are NOT related
to uploaded documents. This is the "general chatbot" mode.

Provides a friendly, helpful AI assistant experience similar to ChatGPT
for questions that don't require document retrieval.
"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage, AIMessage

from config import settings


# --- System Prompt for General Chat ---
CHAT_SYSTEM_PROMPT = """You are a friendly and helpful AI assistant. You can help with:
- General knowledge questions
- Coding help
- Writing assistance
- Math and science
- Creative tasks
- And much more!

GUIDELINES:
1. Be conversational, clear, and helpful.
2. Use markdown formatting when it improves readability.
3. If the user asks about uploaded documents, let them know you'll 
   search the documents for relevant information.
4. Be honest when you don't know something.
5. Keep responses concise but thorough.
"""


class ChatService:
    """
    General chat service for non-document questions.
    
    Uses OpenAI's LLM directly (without RAG) to provide
    a general-purpose conversational AI experience.
    """
    
    def __init__(self):
        """Initialize the chat service with the OpenAI LLM."""
        self.llm = ChatOpenAI(
            model=settings.MODEL_NAME,
            temperature=0.7,  # Higher temperature for more creative responses
            openai_api_key=settings.OPENAI_API_KEY
        )
    
    async def generate_response(
        self,
        message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Generate a general chat response.
        
        Args:
            message: The user's message.
            conversation_history: Optional list of previous messages
                                  with 'role' and 'content' keys.
            
        Returns:
            Dictionary containing:
            - answer: The generated response text
            - sources: Empty list (no document sources for general chat)
            - workflow: Always "chat" to indicate general chat mode
        """
        # Build the message list for the LLM
        messages = [SystemMessage(content=CHAT_SYSTEM_PROMPT)]
        
        # Add conversation history for continuity
        if conversation_history:
            for msg in conversation_history[-6:]:  # Last 6 messages for context
                role = msg.get("role", "user")
                content = msg.get("content", "")
                
                if role == "user":
                    messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    messages.append(AIMessage(content=content))
        
        # Add the current message
        messages.append(HumanMessage(content=message))
        
        # Generate response
        response = await self.llm.ainvoke(messages)
        
        return {
            "answer": response.content,
            "sources": [],  # No sources for general chat
            "workflow": "chat"
        }


# Create a single instance to be used across the application
chat_service = ChatService()
