import logging
from typing import List, Tuple
from app.services.embedder import embedding_service
from app.services.vector_store import vector_store
from app.models import RetrievalResult, SourceCitation
from app.config import settings

logger = logging.getLogger(__name__)

class RAGRetriever:
    """
    Orchestrates the retrieval-augmented generation pipeline.
    Handles query embedding, vector search, filtering, and context assembly.
    """
    
    def __init__(self):
        self.logger = logger
        self.top_k = settings.TOP_K_CHUNKS
        self.min_relevance = settings.MIN_RELEVANCE_SCORE
    
    def retrieve(
        self,
        query: str,
        document_id: str = None,
        top_k: int = None
    ) -> Tuple[List[RetrievalResult], str]:
        """
        Retrieve relevant chunks for a query.
        
        Args:
            query: User query
            document_id: Optional filter by document
            top_k: Number of results to return
            
        Returns:
            Tuple of (retrieval_results, formatted_context)
        """
        if not top_k:
            top_k = self.top_k
        
        try:
            # Step 1: Embed the query
            self.logger.debug(f"Embedding query: {query[:50]}...")
            query_embedding = embedding_service.embed_text(query)
            
            # Step 2: Search vector store
            self.logger.debug(f"Searching for top-{top_k} chunks...")
            results = vector_store.search(
                query_embedding=query_embedding,
                document_id=document_id,
                top_k=top_k * 2  # Get more, then filter
            )
            
            # Step 3: Filter by relevance threshold
            filtered_results = [r for r in results if r.similarity_score >= self.min_relevance]
            
            # Step 4: Keep only top-k
            filtered_results = filtered_results[:top_k]
            
            if not filtered_results:
                self.logger.warning(f"No relevant chunks found for query: {query}")
                return [], ""
            
            # Step 5: Sort by relevance (highest first)
            filtered_results.sort(key=lambda x: x.similarity_score, reverse=True)
            
            # Step 6: Format context for LLM
            context = self._format_context(filtered_results)
            
            self.logger.info(f"Retrieved {len(filtered_results)} relevant chunks (avg score: {sum(r.similarity_score for r in filtered_results) / len(filtered_results):.3f})")
            
            return filtered_results, context
            
        except Exception as e:
            self.logger.error(f"Error retrieving chunks: {str(e)}")
            raise
    
    def _format_context(self, results: List[RetrievalResult]) -> str:
        """
        Format retrieved chunks as context for LLM.
        
        Args:
            results: List of retrieval results
            
        Returns:
            Formatted context string
        """
        context_parts = []
        
        for i, result in enumerate(results, 1):
            source_info = f"[Source: {result.document_name}, Page {result.page_number}]"
            context_parts.append(
                f"Chunk {i}: {source_info}\n{result.text}\n"
            )
        
        context = "\n".join(context_parts)
        return context
    
    def get_source_citations(
        self,
        results: List[RetrievalResult]
    ) -> List[SourceCitation]:
        """
        Convert retrieval results to source citations.
        
        Args:
            results: List of retrieval results
            
        Returns:
            List of SourceCitation objects
        """
        citations = []
        
        for result in results:
            # Create preview (first 150 chars)
            preview = result.text[:150]
            if len(result.text) > 150:
                preview += "..."
            
            citation = SourceCitation(
                document_name=result.document_name,
                page_number=result.page_number,
                chunk_preview=preview,
                relevance_score=round(result.similarity_score, 3)
            )
            citations.append(citation)
        
        return citations

# Global retriever instance
rag_retriever = RAGRetriever()
