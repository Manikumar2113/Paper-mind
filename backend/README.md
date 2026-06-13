# VectraMind Backend API

FastAPI-based backend for the VectraMind PDF chat application. Handles PDF processing, text chunking, embeddings, vector storage, and RAG-powered answer generation.

## 🏗️ Architecture

```
FastAPI Application
├── PDF Processing Service (PyMuPDF)
├── Text Chunking Service
├── Embedding Service (OpenAI)
├── Vector Store (ChromaDB)
├── RAG Retriever
└── LLM Integration (OpenAI)
```

## 📦 Installation

### Prerequisites
- Python 3.9+
- pip
- OpenAI API key

### Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env

# Edit .env and add your OpenAI API key
```

## 🚀 Running the Server

```bash
# Development mode (with auto-reload)
uvicorn app.main:app --reload --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

Access API documentation:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## 📚 API Endpoints

### Upload Endpoints

```
POST /api/upload
  Upload a PDF document for processing
  
  Request: multipart/form-data with file
  Response: {
    document_id: string,
    document_name: string,
    status: "ready"|"processing"|"failed",
    message: string,
    summary: string
  }
```

### Document Endpoints

```
GET /api/documents
  List all uploaded documents
  Response: Array of Document objects

GET /api/documents/{document_id}
  Get detailed information about a document
  Response: Document object with chunks preview

DELETE /api/documents/{document_id}
  Delete a document and all its chunks
  Response: { message, chunks_deleted }
```

### Chat Endpoints

```
POST /api/chat/message
  Send a query and get RAG-powered answer
  
  Request: {
    query: string,
    document_id: string,
    session_id?: string,
    include_sources?: boolean
  }
  
  Response: {
    message: string,
    sources: Array of SourceCitation,
    session_id: string,
    confidence: "High"|"Medium"|"Low"
  }

GET /api/chat/sessions
  List all chat sessions
  Response: Array of sessions

GET /api/chat/sessions/{session_id}
  Get chat history for a session
  Response: ChatHistory object

DELETE /api/chat/sessions/{session_id}
  Delete a chat session
  Response: { message }
```

### Health Endpoints

```
GET /api/health
  Health check
  Response: { status: "healthy", version: "1.0.0" }
```

## 🔧 Configuration

All configuration via environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| OPENAI_API_KEY | required | OpenAI API key |
| OPENAI_MODEL | gpt-4-turbo | LLM model to use |
| EMBEDDING_MODEL | text-embedding-3-small | Embedding model |
| CHUNK_SIZE | 1024 | Tokens per chunk |
| CHUNK_OVERLAP | 256 | Overlap between chunks |
| TOP_K_CHUNKS | 5 | Number of chunks to retrieve |
| MIN_RELEVANCE_SCORE | 0.3 | Minimum similarity score |
| MAX_FILE_SIZE | 50MB | Maximum upload file size |
| VECTOR_DB_TYPE | chromadb | Vector store type |
| LOG_LEVEL | INFO | Logging level |

## 🎯 Service Overview

### PDF Processor
- Extracts text from PDF using PyMuPDF
- Preserves page-level metadata
- Handles various PDF formats and encodings
- Returns text with page-number mapping

**Key Methods:**
```python
extract_text_with_metadata(pdf_path) -> (text, metadata)
extract_text_per_page(pdf_path) -> List[str]
validate_pdf(pdf_path) -> bool
```

### Text Chunker
- Intelligent text segmentation with overlap
- Preserves sentence boundaries
- Maintains page numbers for citations
- Configurable chunk size and overlap

**Algorithm:**
1. Split by sentences
2. Group sentences into target-size chunks
3. Add 20-25% overlap for context preservation
4. Tag each chunk with page number

**Configuration:**
- Default chunk size: 1024 tokens
- Default overlap: 256 tokens (25%)

### Embedding Service
- Converts text to vector embeddings via OpenAI
- Batch processing with batching strategy
- In-memory caching for efficiency
- Retry logic with exponential backoff

**Features:**
- Batch size: 50 texts per API call
- Automatic caching of embeddings
- Rate limit handling with retries
- Token counting with tiktoken

### Vector Store (ChromaDB)
- Persistent vector storage with metadata
- Semantic search via similarity
- Document-scoped filtering
- Metadata tracking (page, chunk_id, timestamp)

**Operations:**
```python
add_chunks(document_id, chunks) -> None
search(query_embedding, document_id, top_k) -> List[RetrievalResult]
delete_document(document_id) -> int
get_document_chunks(document_id) -> List
```

### RAG Retriever
- Orchestrates retrieval pipeline
- Query embedding and vector search
- Result filtering by relevance threshold
- Context assembly for LLM

**Pipeline:**
1. Embed user query
2. Search vector store
3. Filter by relevance (min 0.3)
4. Sort by score
5. Format context

### LLM Service
- Generates answers from context using OpenAI
- System prompt enforces source grounding
- Prevents hallucinations via strict context usage
- Structured response parsing

**System Prompt Strategy:**
```
Answer ONLY from provided context
Cite sources with [Page X] references
If not found, say clearly
Express confidence: High/Medium/Low
```

## 📊 Data Models

### Chunk
```python
class TextChunk:
    text: str
    page_number: int
    chunk_index: int
    word_count: int
    token_count: int
```

### RetrievalResult
```python
class RetrievalResult:
    chunk_id: str
    document_id: str
    document_name: str
    page_number: int
    text: str
    similarity_score: float
    chunk_index: int
```

### SourceCitation
```python
class SourceCitation:
    document_name: str
    page_number: int
    chunk_preview: str
    relevance_score: float
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_chunker.py -v

# Run single test
pytest tests/test_retriever.py::test_retrieve -v
```

### Test Coverage
- Chunking logic and edge cases
- Embedding batch processing
- Vector search and filtering
- LLM response parsing
- Integration tests (PDF → answer)

## 🔍 Debugging

### Enable Verbose Logging
```python
# In app/config.py
LOG_LEVEL = "DEBUG"
```

### Inspect Vector Store
```python
from app.services import vector_store

stats = vector_store.get_stats()
chunks = vector_store.get_document_chunks(document_id)
```

### Check Embeddings Cache
```python
from app.services import embedding_service

cache_size = embedding_service.get_cache_size()
embedding_service.clear_cache()
```

## 📈 Performance Tips

1. **Batch Operations**: Use `embed_batch()` for multiple embeddings
2. **Caching**: Embeddings cached automatically, reducing API calls
3. **Chunk Size**: Larger chunks = fewer API calls but less precise retrieval
4. **Top-K**: Default 5 is good balance; increase for more context
5. **Vector Index**: ChromaDB optimizes with distance-based indexing

## 🚨 Error Handling

All endpoints return standard error responses:

```json
{
  "error": "Error message",
  "details": { "field": "issue" },
  "timestamp": "2024-01-01T12:00:00"
}
```

Common errors:
- `400 Bad Request`: Invalid file or query format
- `404 Not Found`: Document or session not found
- `413 Payload Too Large`: File exceeds size limit
- `500 Internal Server Error`: Processing error (check logs)

## 🔐 Security

- API keys in environment variables (never in code)
- CORS configured for frontend domain
- File size limits enforced
- Input validation via Pydantic
- No sensitive data logged

## 📚 Dependencies

- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **pydantic**: Data validation
- **openai**: LLM and embeddings
- **chromadb**: Vector database
- **pymupdf**: PDF extraction
- **tiktoken**: Token counting

## 🚀 Deployment

### Docker

```bash
docker build -t vectramind-api .
docker run -e OPENAI_API_KEY=sk-... -p 8000:8000 vectramind-api
```

### Environment Variables (Production)

Set these securely in your deployment platform:
- OPENAI_API_KEY
- DATABASE_URL (if using PostgreSQL)
- CORS_ALLOWED_ORIGINS

## 📖 Additional Resources

- [OpenAI API Docs](https://platform.openai.com/docs)
- [ChromaDB Documentation](https://docs.trychroma.com)
- [FastAPI Tutorial](https://fastapi.tiangolo.com)
- [RAG Patterns](https://docs.llamaindex.ai/en/stable/optimizing/production_rag/)

## 🤝 Contributing

Contributions welcome! Please:
1. Write tests for new features
2. Follow existing code style
3. Update docstrings
4. Keep dependencies minimal

## 📝 License

MIT License
