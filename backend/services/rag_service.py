"""
RAG Service Module for the RAG AI Agent.

Implements the complete Retrieval-Augmented Generation pipeline:
1. Retrieve relevant document chunks from ChromaDB
2. Build context from retrieved chunks
3. Generate a contextual answer using the LLM
4. Return the answer with source citations

This is the core "brain" of the document Q&A system.
"""

from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, SystemMessage

from config import settings
from vectorstore.chroma_store import chroma_store


# --- RAG Prompt Template ---
# This prompt instructs the LLM to answer based on provided context
RAG_SYSTEM_PROMPT = """You are a helpful AI assistant specialized in answering questions 
based on provided document context. 

INSTRUCTIONS:
1. Answer the question using ONLY the information from the provided context.
2. If the context doesn't contain enough information, say so clearly.
3. Always cite your sources by mentioning the document name and page number.
4. Be precise and factual — do not hallucinate information.
5. If relevant, quote specific passages from the documents.
6. Format your response clearly using markdown when appropriate.

CONTEXT FROM DOCUMENTS:
{context}
"""

RAG_HUMAN_PROMPT = """Question: {question}

Please provide a detailed answer based on the document context above. 
Include source citations (document name and page number) for every claim."""


class RAGService:
    """
    Retrieval-Augmented Generation service.
    
    Combines document retrieval (ChromaDB) with language generation (OpenAI)
    to answer questions based on uploaded PDF documents.
    """
    
    def __init__(self):
        """Initialize the RAG service with the OpenAI LLM."""
        self.llm = ChatOpenAI(
            model=settings.MODEL_NAME,
            temperature=0.2,  # Low temperature for factual answers
            openai_api_key=settings.OPENAI_API_KEY
        )
        
        # Create the prompt template
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", RAG_SYSTEM_PROMPT),
            ("human", RAG_HUMAN_PROMPT)
        ])
    
    async def answer_question(
        self, 
        question: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Answer a question using the RAG pipeline.
        
        Pipeline:
        1. Search ChromaDB for relevant chunks
        2. Build context string from chunks
        3. Send context + question to LLM
        4. Return answer with source citations
        
        Args:
            question: The user's question in natural language.
            conversation_history: Optional list of previous messages for context.
            
        Returns:
            Dictionary containing:
            - answer: The generated response text
            - sources: List of source citations with page numbers and scores
            - workflow: Always "rag" to indicate this was a RAG response
        """
        # --- Step 1: Retrieve relevant chunks ---
        search_results = chroma_store.similarity_search(query=question, k=4)
        
        if not search_results:
            return {
                "answer": "I couldn't find any relevant information in the uploaded documents. "
                          "Please make sure you've uploaded PDF documents related to your question.",
                "sources": [],
                "workflow": "rag"
            }
        
        # --- Step 2: Build context from retrieved chunks ---
        context = self._build_context(search_results)
        
        # --- Step 3: Generate answer using LLM ---
        prompt_messages = self.prompt.format_messages(
            context=context,
            question=question
        )
        
        # Add conversation history for continuity if provided
        if conversation_history:
            history_text = self._format_history(conversation_history)
            if history_text:
                prompt_messages.insert(1, HumanMessage(
                    content=f"Previous conversation for context:\n{history_text}"
                ))
        
        response = await self.llm.ainvoke(prompt_messages)
        
        # --- Step 4: Format sources ---
        sources = self._format_sources(search_results)
        
        return {
            "answer": response.content,
            "sources": sources,
            "workflow": "rag"
        }
    
    def _build_context(self, search_results: List[Dict[str, Any]]) -> str:
        """
        Build a context string from search results.
        
        Formats each chunk with its source information so the LLM
        knows where each piece of information comes from.
        
        Args:
            search_results: List of search result dictionaries.
            
        Returns:
            Formatted context string for the prompt.
        """
        context_parts = []
        
        for i, result in enumerate(search_results, 1):
            source = result["metadata"].get("source", "Unknown")
            page = result["metadata"].get("page", "?")
            content = result["content"]
            
            context_parts.append(
                f"[Source {i}: {source}, Page {page}]\n{content}"
            )
        
        return "\n\n---\n\n".join(context_parts)
    
    def _format_sources(self, search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Format search results into clean source citations.
        
        Args:
            search_results: Raw search results from ChromaDB.
            
        Returns:
            List of formatted source dictionaries.
        """
        sources = []
        seen = set()  # Avoid duplicate sources
        
        for result in search_results:
            source = result["metadata"].get("source", "Unknown")
            page = result["metadata"].get("page", "?")
            key = f"{source}_p{page}"
            
            if key not in seen:
                seen.add(key)
                sources.append({
                    "filename": source,
                    "page": page,
                    "score": result["score"],
                    "chunk_preview": result["content"][:150] + "..."
                })
        
        return sources
    
    def _format_history(self, history: List[Dict[str, str]]) -> str:
        """
        Format conversation history into a readable string.
        
        Args:
            history: List of message dictionaries with 'role' and 'content'.
            
        Returns:
            Formatted history string.
        """
        if not history:
            return ""
        
        # Only use the last 4 messages for context (to avoid token limits)
        recent = history[-4:]
        parts = []
        
        for msg in recent:
            role = msg.get("role", "user").capitalize()
            content = msg.get("content", "")
            parts.append(f"{role}: {content}")
        
        return "\n".join(parts)


# Create a single instance to be used across the application
rag_service = RAGService()
