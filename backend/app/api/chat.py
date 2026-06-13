import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from datetime import datetime
from app.models import ChatRequest, ChatResponse, ChatHistoryResponse, ChatMessage
from app.services import rag_retriever, llm_service
import uuid

logger = logging.getLogger(__name__)
router = APIRouter()

# In-memory chat storage (in production, use a database)
_chat_sessions = {}
_chat_messages = {}

@router.post("/chat/message")
async def chat_message(request: ChatRequest) -> ChatResponse:
    """
    Process a chat message and return RAG-powered answer with sources.
    
    Flow:
    1. Validate request
    2. Retrieve relevant chunks from vector store
    3. Generate answer using LLM
    4. Format response with sources
    5. Store in chat history
    """
    try:
        # Get or create session
        session_id = request.session_id or str(uuid.uuid4())
        
        if session_id not in _chat_sessions:
            _chat_sessions[session_id] = {
                "document_id": request.document_id,
                "created_at": datetime.now()
            }
            _chat_messages[session_id] = []
        
        # Step 1: Retrieve relevant chunks
        logger.info(f"Retrieving chunks for query: {request.query[:50]}...")
        retrieval_results, context = rag_retriever.retrieve(
            query=request.query,
            document_id=request.document_id
        )
        
        if not retrieval_results:
            answer = "I couldn't find relevant information in the document to answer your question. Could you try rephrasing your question or ask about a different topic?"
            confidence = "Low"
            sources = []
        else:
            # Step 2: Generate answer
            logger.info(f"Generating answer...")
            answer, confidence = llm_service.generate_answer(
                query=request.query,
                context=context
            )
            
            # Step 3: Get source citations
            if request.include_sources:
                sources = rag_retriever.get_source_citations(retrieval_results)
            else:
                sources = []
        
        # Step 4: Store in chat history
        _chat_messages[session_id].append({
            "role": "user",
            "content": request.query,
            "timestamp": datetime.now()
        })
        
        _chat_messages[session_id].append({
            "role": "assistant",
            "content": answer,
            "sources": sources,
            "timestamp": datetime.now()
        })
        
        # Step 5: Build response
        response = ChatResponse(
            message=answer,
            sources=sources,
            session_id=session_id,
            confidence=confidence
        )
        
        logger.info(f"Chat response generated (confidence: {confidence})")
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing chat message: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing request: {str(e)}"
        )

@router.get("/chat/sessions")
async def list_sessions():
    """List all chat sessions"""
    try:
        sessions = []
        for session_id, session_data in _chat_sessions.items():
            message_count = len(_chat_messages.get(session_id, []))
            sessions.append({
                "session_id": session_id,
                "document_id": session_data["document_id"],
                "created_at": session_data["created_at"],
                "message_count": message_count
            })
        
        # Sort by creation time, newest first
        sessions.sort(key=lambda x: x["created_at"], reverse=True)
        return sessions
    except Exception as e:
        logger.error(f"Error listing sessions: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving sessions")

@router.get("/chat/sessions/{session_id}")
async def get_session(session_id: str) -> ChatHistoryResponse:
    """Get chat history for a session"""
    try:
        if session_id not in _chat_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session_data = _chat_sessions[session_id]
        messages = _chat_messages.get(session_id, [])
        
        # Convert to ChatMessage objects
        chat_messages = []
        for msg in messages:
            chat_messages.append(ChatMessage(
                role=msg["role"],
                content=msg["content"],
                sources=msg.get("sources", []),
                timestamp=msg["timestamp"]
            ))
        
        return ChatHistoryResponse(
            session_id=session_id,
            document_id=session_data["document_id"],
            messages=chat_messages,
            created_at=session_data["created_at"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session: {str(e)}")
        raise HTTPException(status_code=500, detail="Error retrieving session")

@router.delete("/chat/sessions/{session_id}")
async def delete_session(session_id: str):
    """Delete a chat session"""
    try:
        if session_id not in _chat_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        del _chat_sessions[session_id]
        if session_id in _chat_messages:
            del _chat_messages[session_id]
        
        return {
            "message": "Session deleted successfully",
            "session_id": session_id
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session: {str(e)}")
        raise HTTPException(status_code=500, detail="Error deleting session")
