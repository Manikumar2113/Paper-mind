import fitz  # PyMuPDF
import logging
from typing import Tuple, List, Dict
from pathlib import Path

logger = logging.getLogger(__name__)

class PDFProcessor:
    """
    Handles PDF extraction and text processing.
    Uses PyMuPDF for reliable text extraction from various PDF formats.
    """
    
    def __init__(self):
        self.logger = logger
    
    def extract_text_with_metadata(self, pdf_path: str) -> Tuple[str, Dict]:
        """
        Extract text from PDF with metadata.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, metadata_dict)
        """
        try:
            pdf_document = fitz.open(pdf_path)
            full_text = ""
            text_by_page = {}
            
            # Extract text from each page
            for page_num, page in enumerate(pdf_document, 1):
                text = page.get_text("text")
                text_by_page[page_num] = text
                full_text += f"\n--- Page {page_num} ---\n{text}"
            
            # Validate extraction
            if not full_text.strip():
                self.logger.warning(f"No text extracted from {pdf_path}")
            
            # Build metadata
            metadata = {
                "page_count": len(pdf_document),
                "file_name": Path(pdf_path).name,
                "file_size": Path(pdf_path).stat().st_size,
                "pdf_title": pdf_document.metadata.get("title", ""),
                "pdf_author": pdf_document.metadata.get("author", ""),
                "text_by_page": text_by_page,
                "total_words": len(full_text.split()),
                "total_characters": len(full_text)
            }
            
            pdf_document.close()
            return full_text, metadata
            
        except Exception as e:
            self.logger.error(f"Error extracting PDF {pdf_path}: {str(e)}")
            raise
    
    def extract_text(self, pdf_path: str) -> str:
        """
        Simple text extraction without metadata.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text as string
        """
        text, _ = self.extract_text_with_metadata(pdf_path)
        return text
    
    def get_page_count(self, pdf_path: str) -> int:
        """Get number of pages in PDF"""
        try:
            pdf_document = fitz.open(pdf_path)
            page_count = len(pdf_document)
            pdf_document.close()
            return page_count
        except Exception as e:
            self.logger.error(f"Error getting page count: {str(e)}")
            raise
    
    def extract_text_per_page(self, pdf_path: str) -> List[str]:
        """
        Extract text separately for each page.
        Useful for maintaining page-level metadata.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of text strings, one per page
        """
        try:
            pdf_document = fitz.open(pdf_path)
            pages_text = []
            
            for page in pdf_document:
                text = page.get_text("text")
                pages_text.append(text)
            
            pdf_document.close()
            return pages_text
            
        except Exception as e:
            self.logger.error(f"Error extracting text per page: {str(e)}")
            raise
    
    @staticmethod
    def validate_pdf(pdf_path: str) -> bool:
        """
        Validate that file is a valid PDF.
        
        Args:
            pdf_path: Path to file
            
        Returns:
            True if valid PDF, False otherwise
        """
        try:
            pdf_document = fitz.open(pdf_path)
            is_valid = len(pdf_document) > 0
            pdf_document.close()
            return is_valid
        except Exception:
            return False

# Global processor instance
pdf_processor = PDFProcessor()
