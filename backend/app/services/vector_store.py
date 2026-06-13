import logging
from typing import List, Dict, Tuple
import chromadb
from chromadb.config import Settings
from app.config import settings
from app.models import RetrievalResult

logger = logging.getLogger(__name__)

class VectorStore:
    """
    Manages vector storage and retrieval using ChromaDB.
    Stores embeddings with metadata for efficient semantic search.
    """
    
    def __init__(self):
        self.logger = logger
        
        # Initialize ChromaDB client
        chroma_settings = Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=settings.PERSIST_DIRECTORY,
            anonymized_telemetry=False
        )
        
        self.client = chromadb.Client(chroma_settings)
        self.collection_name = "vectramind_embeddings"
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "VectraMind PDF embeddings"}
        )
        
        self.logger.info(f"Vector store initialized at {settings.PERSIST_DIRECTORY}")
    
    def add_chunks(self, document_id: str, chunks: List[Dict]) -> None:
        """
        Add text chunks with embeddings to the store.
        
        Args:
            document_id: ID of the source document
            chunks: List of dicts with keys: text, embedding, page_number, chunk_index, metadata
        """
        if not chunks:
            self.logger.warning("No chunks to add to vector store")
            return
        
        try:
            # Prepare data for ChromaDB
            ids = []
            embeddings = []
            metadatas = []
            documents = []
            
            for chunk in chunks:
                chunk_id = f"{document_id}_chunk_{chunk.get('chunk_index', 0)}"
                ids.append(chunk_id)
                embeddings.append(chunk['embedding'])
                documents.append(chunk['text'])
                
                metadata = {
                    "document_id": document_id,
                    "document_name": chunk.get('document_name', ''),
                    "page_number": chunk.get('page_number', 1),
                    "chunk_index": chunk.get('chunk_index', 0),
                    "upload_timestamp": chunk.get('upload_timestamp', ''),
                }
                metadatas.append(metadata)
            
            # Add to collection
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                metadatas=metadatas,
                documents=documents
            )
            
            self.logger.info(f"Added {len(chunks)} chunks for document {document_id}")
            
        except Exception as e:
            self.logger.error(f"Error adding chunks to vector store: {str(e)}")
            raise
    
    def search(
        self,
        query_embedding: List[float],
        document_id: str = None,
        top_k: int = 5
    ) -> List[RetrievalResult]:
        """
        Search for similar chunks using query embedding.
        
        Args:
            query_embedding: Query embedding vector
            document_id: Optional filter by document ID
            top_k: Number of results to return
            
        Returns:
            List of RetrievalResult objects
        """
        try:
            # Build filter if document_id specified
            where_filter = None
            if document_id:
                where_filter = {"document_id": {"$eq": document_id}}
            
            # Query the collection
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                where=where_filter,
                include=["embeddings", "metadatas", "documents", "distances"]
            )
            
            # Parse results
            retrieval_results = []
            
            if results['ids'] and len(results['ids']) > 0:
                for i, (chunk_id, metadata, text, distance) in enumerate(zip(
                    results['ids'][0],
                    results['metadatas'][0],
                    results['documents'][0],
                    results['distances'][0]
                )):
                    # Convert distance to similarity score (0 to 1)
                    # ChromaDB returns distance, convert to similarity
                    similarity_score = 1 - (distance / 2)  # Normalize from -1,1 to 0,1
                    
                    result = RetrievalResult(
                        chunk_id=chunk_id,
                        document_id=metadata.get('document_id', ''),
                        document_name=metadata.get('document_name', ''),
                        page_number=metadata.get('page_number', 1),
                        text=text,
                        similarity_score=max(0, similarity_score),
                        chunk_index=metadata.get('chunk_index', 0)
                    )
                    retrieval_results.append(result)
            
            return retrieval_results
            
        except Exception as e:
            self.logger.error(f"Error searching vector store: {str(e)}")
            raise
    
    def delete_document(self, document_id: str) -> int:
        """
        Delete all chunks belonging to a document.
        
        Args:
            document_id: Document ID to delete
            
        Returns:
            Number of chunks deleted
        """
        try:
            # Get all chunk IDs for this document
            results = self.collection.get(
                where={"document_id": {"$eq": document_id}}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                deleted_count = len(results['ids'])
                self.logger.info(f"Deleted {deleted_count} chunks for document {document_id}")
                return deleted_count
            
            return 0
            
        except Exception as e:
            self.logger.error(f"Error deleting document from vector store: {str(e)}")
            raise
    
    def get_document_chunks(self, document_id: str) -> List[Dict]:
        """
        Get all chunks for a document.
        
        Args:
            document_id: Document ID
            
        Returns:
            List of chunk dictionaries
        """
        try:
            results = self.collection.get(
                where={"document_id": {"$eq": document_id}},
                include=["metadatas", "documents"]
            )
            
            chunks = []
            for chunk_id, metadata, text in zip(
                results['ids'],
                results['metadatas'],
                results['documents']
            ):
                chunks.append({
                    'chunk_id': chunk_id,
                    'text': text,
                    'metadata': metadata
                })
            
            return chunks
            
        except Exception as e:
            self.logger.error(f"Error getting document chunks: {str(e)}")
            raise
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store"""
        try:
            count = self.collection.count()
            return {
                "total_chunks": count,
                "collection_name": self.collection_name,
                "vector_dimension": 1536  # OpenAI embedding dimension
            }
        except Exception as e:
            self.logger.error(f"Error getting vector store stats: {str(e)}")
            return {}

# Global vector store instance
vector_store = VectorStore()
