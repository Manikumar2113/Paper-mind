import logging
import uuid
import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from datetime import datetime
from app.config import settings
from app.models import UploadResponse, DocumentStatus
from app.services import (
    pdf_processor, text_chunker, embedding_service, vector_store
)

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    """
    Upload and process a PDF document.
    
    Process:
    1. Validate file
    2. Save to disk
    3. Extract text
    4. Generate summary
    5. Chunk text
    6. Generate embeddings
    7. Store in vector database
    """
    
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are supported"
            )
        
        # Check file size
        file_content = await file.read()
        file_size = len(file_content)
        
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail=f"File size {file_size} exceeds maximum {settings.MAX_FILE_SIZE}"
            )
        
        # Generate document ID and save file
        document_id = str(uuid.uuid4())
        file_path = os.path.join(settings.UPLOAD_DIRECTORY, f"{document_id}.pdf")
        
        # Save file
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        logger.info(f"Saved uploaded file: {file_path}")
        
        # Extract text and metadata
        logger.info(f"Extracting text from PDF...")
        text, metadata = pdf_processor.extract_text_with_metadata(file_path)
        
        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="PDF contains no extractable text"
            )
        
        page_count = metadata["page_count"]
        text_by_page = metadata["text_by_page"]
        
        # Generate summary (first 500 chars of first meaningful page)
        summary = None
        for page_text in text_by_page.values():
            if page_text.strip():
                summary = page_text[:300].strip()
                if len(page_text) > 300:
                    summary += "..."
                break
        
        # Chunk the text
        logger.info(f"Chunking text...")
        chunks = text_chunker.chunk_text(text, text_by_page)
        chunk_count = len(chunks)
        
        # Generate embeddings for chunks
        logger.info(f"Generating embeddings for {chunk_count} chunks...")
        chunk_texts = [chunk.text for chunk in chunks]
        embeddings = embedding_service.embed_batch(chunk_texts)
        
        # Prepare chunks with embeddings for vector store
        chunks_with_embeddings = []
        for chunk, embedding in zip(chunks, embeddings):
            chunks_with_embeddings.append({
                'text': chunk.text,
                'embedding': embedding,
                'page_number': chunk.page_number,
                'chunk_index': chunk.chunk_index,
                'document_name': file.filename,
                'upload_timestamp': datetime.now().isoformat()
            })
        
        # Store in vector database
        logger.info(f"Storing chunks in vector database...")
        vector_store.add_chunks(document_id, chunks_with_embeddings)
        
        logger.info(f"Document {document_id} processed successfully: {chunk_count} chunks")
        
        return UploadResponse(
            document_id=document_id,
            document_name=file.filename,
            status=DocumentStatus.READY,
            message=f"Successfully processed {page_count} pages into {chunk_count} chunks",
            summary=summary
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )
