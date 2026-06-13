from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class DocumentStatus(str, Enum):
    """Document processing status"""
    PROCESSING = "processing"
    READY = "ready"
    FAILED = "failed"

class SourceCitation(BaseModel):
    """Citation of a source chunk in the response"""
    document_name: str
    page_number: int
    chunk_preview: str = Field(..., max_length=200)
    relevance_score: float = Field(..., ge=0.0, le=1.0)

class ChunkModel(BaseModel):
    """Represents a text chunk from a document"""
    id: str
    document_id: str
    chunk_index: int
    page_number: int
    text: str
    token_count: int

class DocumentMetadata(BaseModel):
    """Metadata about an uploaded document"""
    id: str
    name: str
    file_size: int
    page_count: int
    chunk_count: int
    upload_timestamp: datetime
    summary: Optional[str] = None
    status: DocumentStatus

class DocumentResponse(BaseModel):
    """Response model for document listing"""
    id: str
    name: str
    file_size: int
    page_count: int
    chunk_count: int
    upload_timestamp: datetime
    summary: Optional[str] = None
    status: DocumentStatus

class DocumentDetailResponse(DocumentResponse):
    """Detailed document response with chunks preview"""
    chunks_preview: List[ChunkModel] = []

class UploadRequest(BaseModel):
    """Request body for file upload"""
    pass  # File uploaded as multipart/form-data

class UploadResponse(BaseModel):
    """Response after successful upload"""
    document_id: str
    document_name: str
    status: DocumentStatus
    message: str
    summary: Optional[str] = None

class ChatMessage(BaseModel):
    """Single message in chat conversation"""
    role: str  # 'user' or 'assistant'
    content: str
    sources: Optional[List[SourceCitation]] = None
    timestamp: datetime

class ChatRequest(BaseModel):
    """Request body for chat message"""
    query: str = Field(..., min_length=1, max_length=2000)
    document_id: str
    session_id: Optional[str] = None
    include_sources: bool = True

class ChatResponse(BaseModel):
    """Response from chat endpoint"""
    message: str
    sources: List[SourceCitation] = []
    session_id: str
    confidence: str = Field(..., description="High/Medium/Low")

class ChatHistoryResponse(BaseModel):
    """Chat history for a session"""
    session_id: str
    document_id: str
    messages: List[ChatMessage] = []
    created_at: datetime

class RetrievalResult(BaseModel):
    """Result from vector search"""
    chunk_id: str
    document_id: str
    document_name: str
    page_number: int
    text: str
    similarity_score: float
    chunk_index: int

class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.now)

class StatsResponse(BaseModel):
    """Application statistics"""
    total_documents: int
    total_chunks: int
    total_chats: int
    vector_db_size: int
    last_document_uploaded: Optional[datetime] = None
