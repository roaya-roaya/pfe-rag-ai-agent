"""
ChromaDB Vector Store Module for the RAG AI Agent.

Manages the ChromaDB vector database for storing and retrieving
document embeddings. Provides a clean interface for:
- Adding documents with embeddings
- Similarity search for retrieval
- Listing indexed documents
- Managing collections

ChromaDB is used in persistent mode so data survives server restarts.
"""

from typing import List, Dict, Any, Optional
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document

from config import settings
from utils.helpers import ensure_directory


class ChromaStore:
    """
    Interface to ChromaDB for document storage and retrieval.
    
    Uses OpenAI embeddings to convert text into vectors,
    and ChromaDB to store and search those vectors efficiently.
    """
    
    # Name of the ChromaDB collection where all documents are stored
    COLLECTION_NAME = "rag_documents"
    
    def __init__(self):
        """
        Initialize the ChromaDB store with OpenAI embeddings.
        
        The embedding function converts text into numerical vectors
        that capture semantic meaning, enabling similarity search.
        """
        # Ensure the persistence directory exists
        self.persist_dir = ensure_directory(settings.CHROMA_PERSIST_DIR)
        
        # Initialize the embedding function (OpenAI text-embedding-ada-002)
        self.embedding_function = OpenAIEmbeddings(
            openai_api_key=settings.OPENAI_API_KEY
        )
        
        # Initialize ChromaDB with persistence
        self.vectorstore = Chroma(
            collection_name=self.COLLECTION_NAME,
            embedding_function=self.embedding_function,
            persist_directory=self.persist_dir
        )
    
    def add_documents(self, documents: List[Document]) -> int:
        """
        Add documents to the vector store.
        
        Each document's text is automatically embedded using OpenAI
        and stored in ChromaDB along with its metadata.
        
        Args:
            documents: List of LangChain Document objects with metadata.
            
        Returns:
            Number of documents successfully added.
        """
        if not documents:
            return 0
        
        # Add documents to ChromaDB (embeddings are generated automatically)
        self.vectorstore.add_documents(documents)
        
        print(f"✅ Added {len(documents)} chunks to ChromaDB")
        return len(documents)
    
    def similarity_search(
        self, 
        query: str, 
        k: int = 4
    ) -> List[Dict[str, Any]]:
        """
        Search for the most relevant document chunks.
        
        Converts the query into an embedding and finds the k most
        similar chunks in the vector store using cosine similarity.
        
        Args:
            query: The user's question in natural language.
            k: Number of top results to return (default: 4).
            
        Returns:
            List of dictionaries containing:
            - content: The chunk text
            - metadata: Source file, page number, etc.
            - score: Similarity score (lower = more similar)
        """
        # similarity_search_with_score returns (Document, score) tuples
        results = self.vectorstore.similarity_search_with_score(query, k=k)
        
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": round(float(score), 4)  # Round for readability
            })
        
        return formatted_results
    
    def get_document_list(self) -> List[Dict[str, Any]]:
        """
        Get a list of all indexed documents with their stats.
        
        Returns:
            List of dictionaries with document info:
            - filename: Name of the source file
            - chunks: Number of chunks from this file
            - pages: Set of page numbers indexed
        """
        try:
            # Access the underlying ChromaDB collection
            collection = self.vectorstore._collection
            
            # Get all metadata from the collection
            result = collection.get(include=["metadatas"])
            
            if not result or not result.get("metadatas"):
                return []
            
            # Aggregate by source filename
            docs_map: Dict[str, Dict[str, Any]] = {}
            
            for metadata in result["metadatas"]:
                source = metadata.get("source", "Unknown")
                
                if source not in docs_map:
                    docs_map[source] = {
                        "filename": source,
                        "chunks": 0,
                        "pages": set()
                    }
                
                docs_map[source]["chunks"] += 1
                docs_map[source]["pages"].add(metadata.get("page", 0))
            
            # Convert sets to sorted lists for JSON serialization
            doc_list = []
            for doc_info in docs_map.values():
                doc_list.append({
                    "filename": doc_info["filename"],
                    "chunks": doc_info["chunks"],
                    "pages": sorted(list(doc_info["pages"])),
                    "status": "indexed"
                })
            
            return doc_list
            
        except Exception as e:
            print(f"⚠️ Error getting document list: {e}")
            return []
    
    def get_total_chunks(self) -> int:
        """
        Get the total number of chunks stored in the vector store.
        
        Returns:
            Total number of document chunks.
        """
        try:
            collection = self.vectorstore._collection
            return collection.count()
        except Exception:
            return 0
    
    def has_documents(self) -> bool:
        """
        Check if there are any documents in the vector store.
        
        Returns:
            True if at least one document is indexed.
        """
        return self.get_total_chunks() > 0
    
    def delete_collection(self) -> bool:
        """
        Delete all documents from the vector store.
        
        WARNING: This permanently removes all indexed data.
        
        Returns:
            True if deletion was successful.
        """
        try:
            # Reinitialize with a fresh collection
            self.vectorstore = Chroma(
                collection_name=self.COLLECTION_NAME,
                embedding_function=self.embedding_function,
                persist_directory=self.persist_dir
            )
            self.vectorstore.delete_collection()
            
            # Recreate empty collection
            self.vectorstore = Chroma(
                collection_name=self.COLLECTION_NAME,
                embedding_function=self.embedding_function,
                persist_directory=self.persist_dir
            )
            
            print("🗑️ Vector store cleared")
            return True
        except Exception as e:
            print(f"⚠️ Error deleting collection: {e}")
            return False


# Create a single instance to be used across the application
chroma_store = ChromaStore()
