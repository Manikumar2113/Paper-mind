import logging
from fastapi import APIRouter, HTTPException
from typing import List
from datetime import datetime
from app.models import DocumentResponse, DocumentDetailResponse, ChunkModel, DocumentStatus
from app.services import vector_store

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory document storage (in production, use a database)
_documents_store = {}

@router.get("/documents")
async def list_documents() -> List[DocumentResponse]:
    """List all uploaded documents"""
    try:
        documents = []
        for doc_id, doc_data in _documents_store.items():
            documents.append(DocumentResponse(
                id=doc_id,
                name=doc_data["name"],
                file_size=doc_data["file_size"],
                page_count=doc_data["page_count"],
                chunk_count=doc_data["chunk_count"],
                upload_timestamp=doc_data["upload_timestamp"],
                summary=doc_data.get("summary"),
                status=doc_data.get("status", DocumentStatus.READY)
            ))
        
        # Sort by upload time, newest first
        documents.sort(key=lambda x: x.upload_timestamp, reverse=True)
        return documents
    except Exception as e:
        logger.error(f"Error listing documents: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving documents")

@router.get("/documents/{document_id}")
async def get_document(document_id: str) -> DocumentDetailResponse:
    """Get detailed information about a document"""
    try:
        if document_id not in _documents_store:
            raise HTTPException(status_code=404, detail="Document not found")
        
        doc_data = _documents_store[document_id]
        
        # Get chunks from vector store
        chunks_data = vector_store.get_document_chunks(document_id)
        chunks = [
            ChunkModel(
                id=chunk["chunk_id"],
                document_id=document_id,
                chunk_index=chunk["metadata"]["chunk_index"],
                page_number=chunk["metadata"]["page_number"],
                text=chunk["text"][:200],  # Preview only
                token_count=len(chunk["text"]) // 4  # Rough estimate
            )
            for chunk in chunks_data[:5]  # Show first 5 chunks
        ]
        
        return DocumentDetailResponse(
            id=document_id,
            name=doc_data["name"],
            file_size=doc_data["file_size"],
            page_count=doc_data["page_count"],
            chunk_count=doc_data["chunk_count"],
            upload_timestamp=doc_data["upload_timestamp"],
            summary=doc_data.get("summary"),
            status=doc_data.get("status", DocumentStatus.READY),
            chunks_preview=chunks
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting document: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving document")

@router.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and all its chunks"""
    try:
        if document_id not in _documents_store:
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Delete from vector store
        deleted_count = vector_store.delete_document(document_id)
        
        # Delete from in-memory store
        del _documents_store[document_id]
        
        logger.info(f"Deleted document {document_id} with {deleted_count} chunks")
        
        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "chunks_deleted": deleted_count
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise HTTPException(status_code=500, detail="Error deleting document")

def store_document_metadata(
    document_id: str,
    name: str,
    file_size: int,
    page_count: int,
    chunk_count: int,
    summary: str = None
):
    """Store document metadata (called after successful upload)"""
    _documents_store[document_id] = {
        "name": name,
        "file_size": file_size,
        "page_count": page_count,
        "chunk_count": chunk_count,
        "upload_timestamp": datetime.now(),
        "summary": summary,
        "status": DocumentStatus.READY
    }
