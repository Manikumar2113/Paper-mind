import logging
import re
from typing import List, Dict, Tuple
import tiktoken

logger = logging.getLogger(__name__)

class TextChunk:
    """Represents a chunk of text with metadata"""
    
    def __init__(self, text: str, page_number: int, chunk_index: int, word_count: int):
        self.text = text
        self.page_number = page_number
        self.chunk_index = chunk_index
        self.word_count = word_count
        self.token_count = self._count_tokens(text)
    
    @staticmethod
    def _count_tokens(text: str) -> int:
        """Estimate token count for text (approximate)"""
        try:
            encoding = tiktoken.encoding_for_model("gpt-4-turbo")
            tokens = encoding.encode(text)
            return len(tokens)
        except Exception:
            # Fallback: rough estimate of 1 token per 4 characters
            return len(text) // 4
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "text": self.text,
            "page_number": self.page_number,
            "chunk_index": self.chunk_index,
            "word_count": self.word_count,
            "token_count": self.token_count
        }

class TextChunker:
    """
    Intelligent text chunking with overlap preservation.
    
    Strategy:
    - Split by sentences first to preserve meaning
    - Combine sentences into chunks of target size
    - Overlap chunks by ~20-25% to preserve context across boundaries
    - Track page numbers for citation
    """
    
    def __init__(self, chunk_size: int = 1024, overlap_size: int = 256):
        """
        Initialize chunker.
        
        Args:
            chunk_size: Target size in tokens for each chunk
            overlap_size: Size of overlap between chunks in tokens
        """
        self.chunk_size = chunk_size
        self.overlap_size = overlap_size
        self.logger = logger
    
    def chunk_text(self, text: str, text_by_page: Dict[int, str]) -> List[TextChunk]:
        """
        Chunk text intelligently while preserving context and page numbers.
        
        Args:
            text: Full text from PDF
            text_by_page: Dict mapping page number to page text
            
        Returns:
            List of TextChunk objects
        """
        chunks = []
        chunk_index = 0
        
        # Estimate tokens for each page
        page_token_ranges = self._estimate_page_token_ranges(text_by_page)
        
        sentences = self._split_into_sentences(text)
        if not sentences:
            self.logger.warning("No sentences extracted from text")
            return chunks
        
        current_chunk = []
        current_tokens = 0
        current_page = 1
        
        for sentence in sentences:
            sentence_tokens = self._estimate_tokens(sentence)
            
            # Check if adding this sentence exceeds chunk size
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_text = " ".join(current_chunk)
                chunk = TextChunk(
                    text=chunk_text,
                    page_number=current_page,
                    chunk_index=chunk_index,
                    word_count=len(chunk_text.split())
                )
                chunks.append(chunk)
                chunk_index += 1
                
                # Create overlap: keep last ~25% of sentences
                overlap_sentences = max(1, len(current_chunk) // 4)
                current_chunk = current_chunk[-overlap_sentences:]
                current_tokens = sum(self._estimate_tokens(s) for s in current_chunk)
            
            current_chunk.append(sentence)
            current_tokens += sentence_tokens
            
            # Update current page based on content position
            current_page = self._get_page_for_position(sentence, text_by_page, text)
        
        # Save final chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunk = TextChunk(
                text=chunk_text,
                page_number=current_page,
                chunk_index=chunk_index,
                word_count=len(chunk_text.split())
            )
            chunks.append(chunk)
        
        self.logger.info(f"Created {len(chunks)} chunks from text")
        return chunks
    
    @staticmethod
    def _split_into_sentences(text: str) -> List[str]:
        """
        Split text into sentences while preserving structure.
        Handles common abbreviations and edge cases.
        """
        # Clean text
        text = text.replace('\n', ' ')
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Split by sentence boundaries (simplified)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        # Filter empty sentences
        sentences = [s.strip() for s in sentences if s.strip()]
        
        return sentences
    
    @staticmethod
    def _estimate_tokens(text: str) -> int:
        """Rough estimation of tokens (1 token ≈ 4 characters)"""
        try:
            encoding = tiktoken.encoding_for_model("gpt-4-turbo")
            tokens = encoding.encode(text)
            return len(tokens)
        except Exception:
            return len(text) // 4
    
    @staticmethod
    def _estimate_page_token_ranges(text_by_page: Dict[int, str]) -> Dict[int, Tuple[int, int]]:
        """Estimate token ranges for each page"""
        ranges = {}
        total = 0
        for page_num in sorted(text_by_page.keys()):
            page_tokens = TextChunker._estimate_tokens(text_by_page[page_num])
            ranges[page_num] = (total, total + page_tokens)
            total += page_tokens
        return ranges
    
    @staticmethod
    def _get_page_for_position(text: str, text_by_page: Dict[int, str], full_text: str) -> int:
        """
        Estimate which page a text segment belongs to.
        Returns the page number where this content mostly appears.
        """
        for page_num in sorted(text_by_page.keys()):
            if text[:20] in text_by_page[page_num]:  # Check first 20 chars
                return page_num
        return 1  # Default to page 1

# Global chunker instance
text_chunker = TextChunker()
