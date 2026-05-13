"""
AI Agent Module — LangGraph-based Intelligent Router.

This is the "brain" of the application. The agent analyzes each user
question and intelligently decides which workflow to use:

1. RAG Workflow → When the question is about uploaded documents
2. Chat Workflow → When the question is general/conversational

Architecture (LangGraph StateGraph):
    
    [START] → [classify_node] → [rag_node] → [END]
                              ↘ [chat_node] → [END]

The classify_node uses an LLM to determine the user's intent,
then routes to the appropriate node.
"""

from typing import TypedDict, List, Dict, Any, Optional, Literal
from langgraph.graph import StateGraph, END

from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage

from config import settings
from services.rag_service import rag_service
from services.chat_service import chat_service
from vectorstore.chroma_store import chroma_store


# ============================================
# State Definition
# ============================================

class AgentState(TypedDict):
    """
    State that flows through the LangGraph agent.
    
    Each node reads from and writes to this shared state.
    This is how data passes between nodes in the graph.
    """
    # Input
    question: str                                    # The user's question
    conversation_history: List[Dict[str, str]]       # Previous messages
    
    # Routing decision
    route: str                                       # "rag" or "chat"
    route_reasoning: str                             # Why this route was chosen
    
    # Output
    answer: str                                      # The generated response
    sources: List[Dict[str, Any]]                    # Source citations (RAG only)
    workflow: str                                    # Which workflow was used


# ============================================
# Classification Prompt
# ============================================

CLASSIFY_PROMPT = """You are a routing assistant. Your job is to analyze the user's question 
and decide which workflow should handle it.

AVAILABLE WORKFLOWS:
1. "rag" — Use this when the question is about uploaded documents, files, PDFs, 
   or specific information that would be found in documents. 
   Examples: "What does the document say about...", "Summarize the paper", 
   "What technologies are mentioned in the file?"

2. "chat" — Use this for general questions, greetings, coding help, 
   math, general knowledge, or anything NOT about specific documents.
   Examples: "Hello", "What is Python?", "Help me write code", "Who are you?"

IMPORTANT RULES:
- If there are NO documents uploaded, always choose "chat" regardless of the question.
- If the question mentions "document", "file", "PDF", "paper", "report", or asks about 
  specific content that would be in a document, choose "rag".
- When in doubt between rag and chat, prefer "rag" if documents are available.

Documents currently available: {has_documents}

Respond with ONLY one word: either "rag" or "chat". Nothing else."""


# ============================================
# Graph Nodes
# ============================================

async def classify_node(state: AgentState) -> dict:
    """
    Classification Node — Decides which workflow to use.
    
    Uses a lightweight LLM call to analyze the user's question
    and determine if it should go through RAG or general chat.
    
    This is intentionally simple — a single LLM call with a clear prompt.
    """
    question = state["question"]
    has_docs = chroma_store.has_documents()
    
    # If no documents are uploaded, always use chat
    if not has_docs:
        return {
            "route": "chat",
            "route_reasoning": "No documents uploaded — using general chat."
        }
    
    # Use LLM to classify the question
    llm = ChatOpenAI(
        model=settings.MODEL_NAME,
        temperature=0,  # Deterministic for routing
        openai_api_key=settings.OPENAI_API_KEY
    )
    
    messages = [
        SystemMessage(content=CLASSIFY_PROMPT.format(
            has_documents="Yes" if has_docs else "No"
        )),
        HumanMessage(content=question)
    ]
    
    response = await llm.ainvoke(messages)
    route = response.content.strip().lower()
    
    # Validate the route (fallback to chat if unexpected response)
    if route not in ("rag", "chat"):
        route = "chat"
    
    reasoning = (
        f"Question classified as '{route}'. "
        f"Documents available: {has_docs}."
    )
    
    return {
        "route": route,
        "route_reasoning": reasoning
    }


async def rag_node(state: AgentState) -> dict:
    """
    RAG Node — Handles document-based questions.
    
    Uses the RAG service to:
    1. Search documents for relevant chunks
    2. Generate a contextual answer
    3. Return sources with citations
    """
    result = await rag_service.answer_question(
        question=state["question"],
        conversation_history=state.get("conversation_history", [])
    )
    
    return {
        "answer": result["answer"],
        "sources": result["sources"],
        "workflow": "rag"
    }


async def chat_node(state: AgentState) -> dict:
    """
    Chat Node — Handles general conversational questions.
    
    Uses the chat service for a standard LLM response
    without any document retrieval.
    """
    result = await chat_service.generate_response(
        message=state["question"],
        conversation_history=state.get("conversation_history", [])
    )
    
    return {
        "answer": result["answer"],
        "sources": [],
        "workflow": "chat"
    }


# ============================================
# Routing Function
# ============================================

def route_question(state: AgentState) -> Literal["rag_node", "chat_node"]:
    """
    Routing function — Directs flow based on classification.
    
    Called after classify_node to determine which node
    should process the question next.
    
    Returns:
        Name of the next node to execute.
    """
    if state.get("route") == "rag":
        return "rag_node"
    return "chat_node"


# ============================================
# Build the LangGraph Agent
# ============================================

def build_agent_graph() -> StateGraph:
    """
    Build and compile the LangGraph agent.
    
    Graph structure:
        START → classify_node → (conditional) → rag_node → END
                                              → chat_node → END
    
    Returns:
        Compiled LangGraph StateGraph ready to invoke.
    """
    # Create the graph with our state schema
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("classify_node", classify_node)
    graph.add_node("rag_node", rag_node)
    graph.add_node("chat_node", chat_node)
    
    # Set entry point
    graph.set_entry_point("classify_node")
    
    # Add conditional routing from classify_node
    graph.add_conditional_edges(
        "classify_node",     # Source node
        route_question,       # Routing function
        {                     # Route mapping
            "rag_node": "rag_node",
            "chat_node": "chat_node"
        }
    )
    
    # Both rag_node and chat_node lead to END
    graph.add_edge("rag_node", END)
    graph.add_edge("chat_node", END)
    
    # Compile the graph
    compiled_graph = graph.compile()
    
    print(" AI Agent graph compiled successfully")
    return compiled_graph


# ============================================
# Agent Runner
# ============================================

class AIAgent:
    """
    High-level interface to the LangGraph AI Agent.
    
    Provides a simple `process_message()` method that handles
    the entire flow: classify → route → generate response.
    """
    
    def __init__(self):
        """Initialize the agent by building the graph."""
        self.graph = build_agent_graph()
    
    async def process_message(
        self,
        question: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Process a user message through the AI Agent.
        
        The agent will:
        1. Classify the question (RAG vs Chat)
        2. Route to the appropriate service
        3. Generate and return the response
        
        Args:
            question: The user's question.
            conversation_history: Optional list of previous messages.
            
        Returns:
            Dictionary with answer, sources, workflow, and routing info.
        """
        # Prepare initial state
        initial_state: AgentState = {
            "question": question,
            "conversation_history": conversation_history or [],
            "route": "",
            "route_reasoning": "",
            "answer": "",
            "sources": [],
            "workflow": ""
        }
        
        # Run the graph
        result = await self.graph.ainvoke(initial_state)
        
        return {
            "answer": result.get("answer", "I'm sorry, I couldn't generate a response."),
            "sources": result.get("sources", []),
            "workflow": result.get("workflow", "unknown"),
            "route_reasoning": result.get("route_reasoning", "")
        }


# Create a single instance to be used across the application
ai_agent = AIAgent()
