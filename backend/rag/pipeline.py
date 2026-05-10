from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import logging
import asyncio

logger = logging.getLogger(__name__)

class BaseRAGComponent(ABC):
    """Abstract base class for RAG pipeline components."""
    
    @abstractmethod
    async def process(self, input_data: Any) -> Any:
        """Process input data and return results."""
        pass

class DocumentProcessor(BaseRAGComponent):
    """Processes and chunks documents for the RAG pipeline."""
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a document and split it into chunks.
        
        Args:
            input_data: Dictionary containing:
                - content: The document content
                - metadata: Optional metadata about the document
                
        Returns:
            Dictionary containing chunks and metadata
        """
        content = input_data.get("content", "")
        metadata = input_data.get("metadata", {})
        
        if not content:
            return {"error": "No content provided"}
        
        # Simple chunking by paragraphs (in a real system, this would be more sophisticated)
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        chunks = []
        
        for i, paragraph in enumerate(paragraphs):
            # Further split large paragraphs
            if len(paragraph) > 500:
                sentences = [s.strip() for s in paragraph.split('.') if s.strip()]
                current_chunk = ""
                for sentence in sentences:
                    if len(current_chunk + sentence) < 500:
                        current_chunk += sentence + ". "
                    else:
                        if current_chunk:
                            chunks.append({
                                "content": current_chunk.strip(),
                                "metadata": {
                                    **metadata,
                                    "chunk_id": len(chunks),
                                    "source_paragraph": i
                                }
                            })
                        current_chunk = sentence + ". "
                if current_chunk:
                    chunks.append({
                        "content": current_chunk.strip(),
                        "metadata": {
                            **metadata,
                            "chunk_id": len(chunks),
                            "source_paragraph": i
                        }
                    })
            else:
                chunks.append({
                    "content": paragraph,
                    "metadata": {
                        **metadata,
                        "chunk_id": len(chunks),
                        "source_paragraph": i
                    }
                })
        
        return {
            "chunks": chunks,
            "chunk_count": len(chunks),
            "original_metadata": metadata
        }

class EmbeddingGenerator(BaseRAGComponent):
    """Generates embeddings for text chunks."""
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        # In a real implementation, we would load the actual model here
        # For now, we'll simulate embedding generation
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate embeddings for text chunks.
        
        Args:
            input_data: Dictionary containing:
                - chunks: List of text chunks with metadata
                
        Returns:
            Dictionary containing chunks with embeddings
        """
        chunks = input_data.get("chunks", [])
        
        if not chunks:
            return {"error": "No chunks provided"}
        
        # Simulate embedding generation (in reality, we'd use a sentence transformer model)
        embedded_chunks = []
        for chunk in chunks:
            # Simulate a 384-dimensional embedding vector
            import random
            embedding = [random.random() for _ in range(384)]
            
            embedded_chunks.append({
                **chunk,
                "embedding": embedding
            })
        
        return {
            "embedded_chunks": embedded_chunks,
            "embedding_dimension": 384,
            "model_used": self.model_name
        }

class VectorStore(BaseRAGComponent):
    """Stores and retrieves vectors from a vector database."""
    
    def __init__(self, collection_name: str = "documents"):
        self.collection_name = collection_name
        # In a real implementation, we would connect to Qdrant here
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Store or retrieve vectors.
        
        Args:
            input_data: Dictionary containing:
                - operation: Either "store" or "search"
                - embedded_chunks: Chunks with embeddings (for store)
                - query_embedding: Embedding vector for search (for search)
                - limit: Number of results to return (for search)
                
        Returns:
            Dictionary containing storage confirmation or search results
        """
        operation = input_data.get("operation", "store")
        
        if operation == "store":
            embedded_chunks = input_data.get("embedded_chunks", [])
            
            if not embedded_chunks:
                return {"error": "No embedded chunks provided for storage"}
            
            # Simulate storing vectors
            stored_count = len(embedded_chunks)
            
            return {
                "operation": "store",
                "collection": self.collection_name,
                "stored_count": stored_count,
                "status": "completed"
            }
            
        elif operation == "search":
            query_embedding = input_data.get("query_embedding")
            limit = input_data.get("limit", 5)
            
            if query_embedding is None:
                return {"error": "No query embedding provided for search"}
            
            # Simulate vector search
            # In reality, we would query Qdrant with the embedding
            search_results = []
            for i in range(min(limit, 3)):  # Simulate 3 results
                search_results.append({
                    "id": f"doc_{i}",
                    "score": 0.9 - (i * 0.1),  # Decreasing relevance scores
                    "content": f"Simulated search result {i+1}",
                    "metadata": {
                        "source": f"document_{i}",
                        "chunk_id": i
                    }
                })
            
            return {
                "operation": "search",
                "query_embedding_length": len(query_embedding),
                "results": search_results,
                "result_count": len(search_results)
            }
        
        else:
            return {"error": f"Unknown operation: {operation}"}

class RAGPipeline:
    """Complete RAG pipeline combining document processing, embedding, and vector storage."""
    
    def __init__(self):
        self.document_processor = DocumentProcessor()
        self.embedding_generator = EmbeddingGenerator()
        self.vector_store = VectorStore()
    
    async def add_document(self, content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Add a document to the RAG pipeline.
        
        Args:
            content: The document content
            metadata: Optional metadata about the document
            
        Returns:
            Dictionary containing processing results
        """
        if metadata is None:
            metadata = {}
        
        # Step 1: Process document into chunks
        process_result = await self.document_processor.process({
            "content": content,
            "metadata": metadata
        })
        
        if "error" in process_result:
            return process_result
        
        # Step 2: Generate embeddings for chunks
        embed_result = await self.embedding_generator.process({
            "chunks": process_result["chunks"]
        })
        
        if "error" in embed_result:
            return embed_result
        
        # Step 3: Store embedded chunks in vector database
        store_result = await self.vector_store.process({
            "operation": "store",
            "embedded_chunks": embed_result["embedded_chunks"]
        })
        
        if "error" in store_result:
            return store_result
        
        return {
            "document_processed": True,
            "chunks_created": process_result["chunk_count"],
            "embeddings_generated": len(embed_result["embedded_chunks"]),
            "vectors_stored": store_result["stored_count"],
            "metadata": metadata
        }
    
    async def query(self, query_text: str, limit: int = 5) -> Dict[str, Any]:
        """Query the RAG pipeline.
        
        Args:
            query_text: The query text
            limit: Maximum number of results to return
            
        Returns:
            Dictionary containing query results
        """
        if not query_text:
            return {"error": "No query text provided"}
        
        # Step 1: Generate embedding for query
        # We'll reuse the embedding generator but need to adapt it for single text
        # For simplicity, we'll simulate this step
        import random
        query_embedding = [random.random() for _ in range(384)]
        
        # Step 2: Search vector database
        search_result = await self.vector_store.process({
            "operation": "search",
            "query_embedding": query_embedding,
            "limit": limit
        })
        
        if "error" in search_result:
            return search_result
        
        return {
            "query": query_text,
            "results": search_result["results"],
            "result_count": search_result["result_count"]
        }

# Global RAG pipeline instance
rag_pipeline = RAGPipeline()