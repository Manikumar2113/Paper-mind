import logging
import time
from typing import List
import openai
from app.config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    """
    Generates embeddings for text using OpenAI API.
    Includes batching, caching, and error handling.
    """
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.EMBEDDING_MODEL
        self.batch_size = 50
        self.logger = logger
        self._cache = {}  # Simple in-memory cache
    
    def embed_text(self, text: str) -> List[float]:
        """
        Get embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        # Check cache
        if text in self._cache:
            return self._cache[text]
        
        # Get embedding from API
        embedding = self._call_embedding_api([text])[0]
        
        # Cache it
        self._cache[text] = embedding
        
        return embedding
    
    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Get embeddings for multiple texts.
        Handles batching to stay within API limits.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        uncached_texts = []
        uncached_indices = []
        
        # Separate cached from uncached
        for i, text in enumerate(texts):
            if text in self._cache:
                embeddings.append(self._cache[text])
            else:
                uncached_texts.append(text)
                uncached_indices.append(i)
        
        if not uncached_texts:
            # All texts were cached
            return embeddings
        
        # Process uncached texts in batches
        all_new_embeddings = []
        for i in range(0, len(uncached_texts), self.batch_size):
            batch = uncached_texts[i:i + self.batch_size]
            batch_embeddings = self._call_embedding_api(batch)
            all_new_embeddings.extend(batch_embeddings)
            
            # Cache them
            for text, embedding in zip(batch, batch_embeddings):
                self._cache[text] = embedding
        
        # Reconstruct embeddings in original order
        result = embeddings
        for idx, embedding in zip(uncached_indices, all_new_embeddings):
            result.insert(idx, embedding)
        
        return result
    
    def _call_embedding_api(self, texts: List[str]) -> List[List[float]]:
        """
        Call OpenAI embedding API with retry logic.
        
        Args:
            texts: Texts to embed
            
        Returns:
            List of embeddings
        """
        max_retries = 3
        retry_delay = 1
        
        for attempt in range(max_retries):
            try:
                response = openai.Embedding.create(
                    model=self.model,
                    input=texts
                )
                
                # Extract embeddings from response
                embeddings = [item['embedding'] for item in response['data']]
                return embeddings
                
            except openai.error.RateLimitError:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                    self.logger.warning(f"Rate limited. Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                else:
                    raise
            except Exception as e:
                self.logger.error(f"Error calling embedding API: {str(e)}")
                raise
        
        raise Exception("Failed to get embeddings after retries")
    
    def clear_cache(self):
        """Clear the embedding cache"""
        self._cache.clear()
        self.logger.info("Embedding cache cleared")
    
    def get_cache_size(self) -> int:
        """Get current cache size"""
        return len(self._cache)

# Global embedding service instance
embedding_service = EmbeddingService()
