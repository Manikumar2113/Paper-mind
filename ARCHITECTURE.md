# VectraMind Architecture Documentation

## System Overview

VectraMind is built on a modern microservices architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend Layer                            │
│  ┌────────────────┬──────────────┬──────────────┐           │
│  │ Landing Page   │   Dashboard  │ Document     │           │
│  │ (Marketing)    │   (App)      │ Details      │           │
│  └────────────────┴──────────────┴──────────────┘           │
│  Technology: Next.js, React, TypeScript, Tailwind CSS       │
│  Port: 3000                                                  │
└──────────────────────────────────────────────────────────────┘
                           ↓ HTTP/JSON
┌──────────────────────────────────────────────────────────────┐
│                    API Gateway Layer                         │
│                  Next.js API Routes                          │
│  ├── /api/documents/*                                        │
│  ├── /api/chat/*                                             │
│  └── /api/upload/*                                           │
└──────────────────────────────────────────────────────────────┘
                           ↓ HTTP
┌──────────────────────────────────────────────────────────────┐
│                   Backend Service Layer                      │
│                     FastAPI (Python)                         │
│  Port: 8000                                                  │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Service Layer                         │    │
│  ├─ PDF Processor (PyMuPDF)                          │    │
│  ├─ Text Chunker (Intelligent overlap)               │    │
│  ├─ Embedding Service (OpenAI)                       │    │
│  ├─ Vector Store Manager (ChromaDB/FAISS)           │    │
│  ├─ RAG Retriever                                    │    │
│  └─ LLM Orchestrator                                 │    │
│  └────────────────────────────────────────────────────┘    │
│                                                              │
│  ┌────────────────────────────────────────────────────┐    │
│  │              Data Layer                            │    │
│  ├─ PostgreSQL (Document metadata)                   │    │
│  ├─ Vector Store (ChromaDB/FAISS)                    │    │
│  ├─ File Storage (Local/S3)                          │    │
│  └────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────┘
                    ↓ External APIs
        ┌───────────────────────────┐
        │   OpenAI (Embeddings+LLM) │
        │   - text-embedding-3-small│
        │   - gpt-4-turbo           │
        └───────────────────────────┘
```

## Data Flow Diagram

### Upload Pipeline

```
User selects PDF(s)
     ↓
Frontend validates file (size, type)
     ↓
POST /api/upload
     ↓
Backend: PDF Processor
  ├─ Extract text with PyMuPDF
  ├─ Parse metadata (pages, creation date)
  └─ Validate content not empty
     ↓
Backend: Chunker
  ├─ Split text intelligently
  ├─ Preserve sentence/paragraph boundaries
  ├─ Add 20% overlap between chunks
  └─ Tag each chunk with page number
     ↓
Backend: Embedding Service
  ├─ Batch chunks (avoid rate limits)
  ├─ Call OpenAI Embedding API
  ├─ Store embeddings with metadata
  └─ Add to vector store index
     ↓
Backend: Metadata Storage
  ├─ Save document record to DB
  ├─ Store chunk metadata
  └─ Generate document summary
     ↓
Response: Upload confirmation + summary
```

### Query Pipeline

```
User enters question in chat
     ↓
Frontend: ChatInput validates input
     ↓
POST /api/chat with query + document_id
     ↓
Backend: Query Embedding
  └─ Convert question to embedding
     ↓
Backend: Vector Search
  ├─ Similarity search in vector store
  ├─ Retrieve top-5 most similar chunks
  ├─ Filter by relevance threshold (0.3)
  └─ Return chunks with scores and metadata
     ↓
Backend: RAG Context Assembly
  ├─ Format retrieved chunks as context
  ├─ Add source attribution metadata
  └─ Ensure context fits in LLM token limit
     ↓
Backend: LLM Call
  ├─ Send system prompt (answer only from context)
  ├─ Include user query
  ├─ Provide retrieved context
  └─ Request source citations
     ↓
Backend: Post-Processing
  ├─ Extract LLM response
  ├─ Parse citations from response
  ├─ Verify citations exist in context
  └─ Build response with source links
     ↓
Response: Chat message + sources panel
```

## Key Service Details

### PDF Processing Service

**Purpose:** Reliable text extraction from PDF files

```python
class PDFProcessor:
    - extract_text(pdf_path) → str
    - extract_with_metadata() → (str, dict)
    - get_page_count() → int
    - extract_text_per_page() → List[str]
```

**Features:**
- Handles various PDF formats and encodings
- Extracts page numbers for citation
- Detects and skips image-only pages
- Cleans extracted text (extra whitespace, encoding issues)
- Batch processing for multiple files
- Error recovery with detailed logging

**Error Handling:**
- Corrupt PDF detection with fallback OCR
- Encoding issues with charset detection
- Large file handling with streaming
- Missing text extraction clear messaging

### Chunking Service

**Purpose:** Intelligent text segmentation for optimal retrieval

```python
class TextChunker:
    - chunk_text(text, chunk_size, overlap) → List[Chunk]
    - preserve_boundaries() → bool
    - get_chunk_metadata() → dict
```

**Algorithm:**
- Sentence-boundary aware splitting
- Configurable chunk size (default 1024 tokens)
- Overlap to preserve context (default 256 tokens / 25%)
- Metadata tracking: page number, position, word count

**Quality Metrics:**
- Min chunk size: 200 tokens (avoid sparse context)
- Max chunk size: 2000 tokens (fits in context window)
- Overlap ratio: 20-30% (balances context preservation vs. redundancy)
- Paragraph preservation: Sentences kept intact within chunks

### Embedding Service

**Purpose:** Convert text to vector representations

```python
class EmbeddingService:
    - embed_text(text) → np.array
    - embed_batch(texts) → List[np.array]
    - get_model_info() → dict
```

**Configuration:**
- Model: `text-embedding-3-small` (efficient, 1536 dimensions)
- Batch size: 50 (optimize API calls)
- Retry logic: 3 attempts with exponential backoff
- Cost optimization: Smaller model for speed vs. larger for accuracy

**Caching:**
- Client-side caching of query embeddings
- Server-side batch processing
- Skip re-embedding on duplicate queries

### Vector Store

**Purpose:** Efficient similarity search across embeddings

```python
class VectorStore:
    - add_chunks(chunks: List[Chunk]) → None
    - search(query_embedding, top_k=5) → List[SearchResult]
    - delete_document(doc_id) → None
    - get_stats() → dict
```

**Technologies:**
- **Primary:** ChromaDB (production-ready, persistent, easy scaling)
- **Alternative:** FAISS (ultra-fast, suitable for larger datasets)

**Metadata Storage:**
- Document ID (reference to source document)
- Chunk ID (for tracking)
- Page number (for citations)
- Chunk text (for display)
- Upload timestamp

### RAG Retriever

**Purpose:** Orchestrate retrieval-augmented generation

```python
class RAGRetriever:
    - retrieve(query, top_k=5) → RetrievalResult
    - format_context(chunks) → str
    - filter_by_relevance(chunks, threshold=0.3) → List
```

**Retrieval Logic:**
1. Embed user query
2. Search vector store for similar chunks
3. Score by relevance (cosine similarity)
4. Filter by minimum threshold (0.3)
5. Re-rank by recency (bonus to recent uploads)
6. Return top-k with scores

**Context Assembly:**
- Format chunks with clear separators
- Include source metadata (page, doc name)
- Estimate total tokens
- Truncate if needed (keep highest-scoring chunks)

### LLM Service

**Purpose:** Generate grounded answers from context

```python
class LLMService:
    - generate(query, context, history) → str
    - stream_generate() → Generator
    - extract_citations(response) → List[Citation]
```

**System Prompt:**
```
You are an expert document analyst helping users understand their PDFs.
Answer questions based ONLY on the provided document context.
If the answer is not in the context, say clearly: "This information is not in the provided documents."

Format your response with:
1. Clear, concise answer
2. Citations in format: [Page X, Chunk Y]
3. Confidence level: High/Medium/Low based on context clarity

Retrieved context from PDF:
{context}

User question: {query}

Remember: Only use provided context. No external knowledge.
```

**Features:**
- Streaming responses for better UX
- Citation extraction and validation
- Confidence scoring based on relevance
- Hallucination prevention via strict context enforcement
- Temperature setting (0.3 for factuality)

## Database Schema

### PostgreSQL Tables

```sql
-- Documents table
CREATE TABLE documents (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500),
    file_size INTEGER,
    page_count INTEGER,
    upload_timestamp TIMESTAMP,
    summary TEXT,
    status ENUM('processing', 'ready', 'failed'),
    error_message TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Chunks table
CREATE TABLE chunks (
    id UUID PRIMARY KEY,
    document_id UUID REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index INTEGER,
    page_number INTEGER,
    text TEXT NOT NULL,
    token_count INTEGER,
    embedding_id UUID,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Chat sessions table
CREATE TABLE chat_sessions (
    id UUID PRIMARY KEY,
    document_id UUID REFERENCES documents(id),
    created_at TIMESTAMP DEFAULT NOW(),
    last_activity TIMESTAMP
);

-- Chat messages table
CREATE TABLE chat_messages (
    id UUID PRIMARY KEY,
    session_id UUID REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role ENUM('user', 'assistant'),
    content TEXT NOT NULL,
    sources TEXT, -- JSON array of source citations
    created_at TIMESTAMP DEFAULT NOW()
);

-- Search history for analytics
CREATE TABLE search_history (
    id UUID PRIMARY KEY,
    document_id UUID REFERENCES documents(id),
    query TEXT,
    results_count INTEGER,
    response_time_ms INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Vector Store Metadata

ChromaDB stores embeddings with metadata:

```json
{
  "embedding": [0.123, -0.456, ...],
  "metadata": {
    "document_id": "doc-123",
    "document_name": "research-paper.pdf",
    "chunk_id": "chunk-456",
    "page_number": 3,
    "chunk_index": 12,
    "text_preview": "The methodology section describes...",
    "upload_timestamp": 1718169600000
  }
}
```

## API Endpoints

### Document Management

```
POST   /api/documents/upload
GET    /api/documents
GET    /api/documents/{id}
DELETE /api/documents/{id}
GET    /api/documents/{id}/summary
GET    /api/documents/{id}/chunks
```

### Chat

```
POST   /api/chat/message
GET    /api/chat/sessions
GET    /api/chat/sessions/{id}
GET    /api/chat/sessions/{id}/messages
```

### Admin

```
GET    /api/health
GET    /api/stats
POST   /api/reindex
```

## Performance Optimization

### Frontend

- Code splitting with dynamic imports
- Image optimization with Next.js Image
- Incremental Static Regeneration (ISR)
- Client-side request caching with React Query
- Debounced search input
- Virtual scrolling for large chat histories

### Backend

- Connection pooling for DB
- Batch API calls to OpenAI
- Embedding caching layer
- Async processing for uploads
- Index optimization in vector store
- Request compression with gzip

### Network

- CDN for static assets
- API response compression
- HTTP/2 with server push
- Lazy loading of dependencies
- Service worker for offline support

## Deployment Architecture

### Local Development
```
Frontend (port 3000) ←→ Backend (port 8000)
    ↓
PostgreSQL (local)
Vector Store (local)
```

### Production (Recommended)
```
CloudFlare CDN
    ↓
Vercel (Frontend)
    ↓
Railway/Heroku (FastAPI)
    ↓
AWS RDS (PostgreSQL)
AWS S3 (File storage)
Qdrant Cloud (Vector DB)
```

## Security Architecture

### API Security
- CORS whitelist for frontend domain
- Rate limiting: 100 req/min per IP
- File upload validation (extension, size, content)
- Input sanitization for user queries
- HTTPS only in production

### Data Protection
- Environment variables for secrets
- Database encryption at rest
- API keys never logged
- Secure file deletion on document removal
- GDPR compliance for data retention

## Monitoring & Observability

### Logging
- Structured JSON logging
- Log levels: DEBUG, INFO, WARNING, ERROR
- Request/response logging for API calls
- Error tracking with stack traces

### Metrics
- API response times per endpoint
- Document processing duration
- Embedding API costs
- Vector search latency
- LLM API usage and costs
- Error rates and types

### Alerts
- Failed uploads (>3 retries)
- API quota exhaustion
- Unusual spike in costs
- Search latency >2 seconds
- Error rate >5%

## Scalability Considerations

### Horizontal Scaling
- Stateless API design enables load balancing
- Database can handle multiple backend instances
- Vector store supports distributed retrieval

### Data Scaling
- Chunk pagination for large documents
- Top-K retrieval instead of full scan
- Embedding caching reduces API calls
- Batch processing for bulk uploads

### Cost Optimization
- Smaller embedding model (3-small vs 3-large)
- Query caching to reduce embeddings
- Scheduled vector store cleanup
- Monitoring OpenAI spend per user

## Future Enhancements

1. **Authentication & Multi-tenancy**
   - User accounts with auth0
   - Document sharing between users
   - Usage-based billing

2. **Advanced RAG**
   - Multi-document retrieval
   - Query expansion and refinement
   - Hybrid search (keyword + semantic)

3. **Analytics**
   - Document popularity tracking
   - Query trend analysis
   - User engagement metrics

4. **ML Improvements**
   - Fine-tuned embeddings for domain
   - Custom summarization models
   - Query intent classification

5. **UI Enhancements**
   - Real-time collaboration
   - Full-text search across documents
   - Export chat to PDF/markdown
   - Voice input for queries

6. **Integrations**
   - Slack bot for document queries
   - Google Drive/OneDrive sync
   - Email export capabilities
