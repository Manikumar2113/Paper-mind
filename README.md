# VectraMind - AI-Powered PDF Chat Agent

A production-grade full-stack application for intelligent document retrieval and conversation. Upload PDFs, ask questions in natural language, and receive accurate answers with source citations powered by RAG (Retrieval-Augmented Generation).

## 🎯 Features

- **Multi-PDF Upload**: Drag-and-drop interface for uploading multiple PDF documents
- **Intelligent Chunking**: Smart text extraction with overlapping chunks for better context
- **Semantic Search**: Vector-based retrieval of relevant document sections
- **RAG Pipeline**: Combines semantic search with LLM for accurate, source-grounded answers
- **Source Citations**: Every answer includes page numbers and cited source chunks
- **Chat History**: Persistent conversation history per document session
- **Document Management**: Upload tracking, document summaries, and metadata
- **Dark Mode**: Full dark/light theme support
- **Responsive Design**: Optimized for desktop, tablet, and mobile
- **Production UI**: Premium AI SaaS aesthetic with modern design

## 🏗️ Architecture

### System Design

```
User Interface (Next.js + React)
    ↓
Backend API (FastAPI)
    ├── PDF Processing Service (PyMuPDF)
    ├── Chunking Service (Intelligent overlap)
    ├── Embedding Service (OpenAI)
    ├── Vector Store (ChromaDB/FAISS)
    └── RAG Retrieval Engine
    ↓
LLM (OpenAI API)
    ↓
Chat Response with Sources
```

### Technology Stack

**Frontend:**
- Next.js 14+ (React, TypeScript, SSR)
- Tailwind CSS (styling)
- TanStack Query (data fetching)
- Zustand (state management)
- Radix UI (accessible components)

**Backend:**
- FastAPI (Python)
- Pydantic (validation)
- ChromaDB/FAISS (vector storage)
- PyMuPDF (PDF parsing)
- LangChain (orchestration)

**Infrastructure:**
- OpenAI API (embeddings & LLM)
- PostgreSQL (optional for production)

## 📁 Project Structure

```
Paper-mind/
├── frontend/                          # Next.js application
│   ├── app/
│   │   ├── layout.tsx                 # Root layout
│   │   ├── page.tsx                   # Landing page
│   │   ├── dashboard/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx               # Main chat interface
│   │   │   └── document/[id]/page.tsx # Document details
│   │   └── api/
│   │       ├── chat/route.ts          # Chat endpoint
│   │       ├── upload/route.ts        # File upload endpoint
│   │       └── documents/route.ts     # Document listing
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Navbar.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── ThemeProvider.tsx
│   │   ├── chat/
│   │   │   ├── ChatContainer.tsx
│   │   │   ├── ChatMessage.tsx
│   │   │   ├── ChatInput.tsx
│   │   │   └── SourcesPanel.tsx
│   │   ├── upload/
│   │   │   ├── DragDropZone.tsx
│   │   │   ├── UploadProgress.tsx
│   │   │   └── FilePreview.tsx
│   │   └── common/
│   │       ├── LoadingSpinner.tsx
│   │       ├── EmptyState.tsx
│   │       └── ErrorBoundary.tsx
│   ├── lib/
│   │   ├── api.ts                    # API client
│   │   ├── hooks/
│   │   │   ├── useChat.ts
│   │   │   ├── useDocuments.ts
│   │   │   └── useUpload.ts
│   │   ├── utils/
│   │   │   ├── formatters.ts
│   │   │   ├── validators.ts
│   │   │   └── constants.ts
│   │   └── store/
│   │       └── useAppStore.ts
│   ├── styles/
│   │   ├── globals.css
│   │   └── animations.css
│   ├── public/
│   │   ├── fonts/
│   │   └── icons/
│   ├── .env.local
│   ├── .env.example
│   ├── package.json
│   └── tsconfig.json
│
├── backend/                           # FastAPI application
│   ├── app/
│   │   ├── main.py                   # FastAPI app entry
│   │   ├── config.py                 # Configuration
│   │   ├── models.py                 # Pydantic models
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py              # Chat endpoints
│   │   │   ├── documents.py         # Document endpoints
│   │   │   └── upload.py            # Upload endpoints
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── pdf_processor.py     # PDF extraction
│   │   │   ├── chunker.py           # Text chunking
│   │   │   ├── embedder.py          # Embedding generation
│   │   │   ├── vector_store.py      # Vector DB operations
│   │   │   ├── retriever.py         # RAG retrieval
│   │   │   └── llm.py               # LLM interaction
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── logger.py
│   │       └── decorators.py
│   ├── tests/
│   │   ├── test_chunker.py
│   │   ├── test_embedder.py
│   │   ├── test_retriever.py
│   │   └── test_integration.py
│   ├── requirements.txt
│   ├── .env
│   ├── .env.example
│   ├── Dockerfile
│   └── README.md
│
├── docker-compose.yml                # Local development setup
├── .env.example                      # Root env template
└── ARCHITECTURE.md                   # Detailed architecture docs
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+ and npm
- Python 3.9+
- OpenAI API key
- Git

### Setup Instructions

#### 1. Clone and Install

```bash
# Clone repository
git clone https://github.com/yourusername/VectraMind.git
cd Paper-mind

# Create env files
cp .env.example .env.local
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your OpenAI API key

# Run FastAPI server
uvicorn app.main:app --reload --port 8000
```

#### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env.local
# Edit .env.local with backend URL

# Run development server
npm run dev
```

#### 4. Access Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 📚 How It Works

### 1. PDF Upload & Processing

- User uploads PDF via drag-and-drop
- Backend extracts text using PyMuPDF with OCR support
- Metadata (filename, upload date) stored for tracking
- Document receives unique ID for reference

### 2. Intelligent Chunking

- Text split into overlapping chunks (512-1024 tokens)
- Overlap preserves context across chunk boundaries
- Preserves paragraph/sentence structure
- Each chunk tagged with source page number

**Example:**
```
Original text: "The quick brown fox jumps over the lazy dog. The dog was sleeping peacefully."

Chunk 1: "The quick brown fox jumps over the lazy dog. The dog was" (page 1)
Chunk 2: "over the lazy dog. The dog was sleeping peacefully." (page 1)
```

### 3. Embedding Generation

- Each chunk converted to vector embedding via OpenAI API
- Embeddings stored in vector database with metadata
- Fast retrieval enabled through similarity indexing
- Supports batch processing for efficiency

### 4. Semantic Retrieval (RAG)

When user queries:
1. Query converted to embedding using same model
2. Similarity search returns top-k relevant chunks
3. Retrieved chunks ranked by relevance score
4. Chunks sent to LLM with source metadata

**Retrieval Logic:**
```
User Query → Embedding → Vector Search → Top-5 Chunks + Scores → LLM Context
```

### 5. Answer Generation

- LLM receives system prompt requiring source-grounded answers
- Retrieved chunks provided as context
- LLM generates answer with instruction to cite sources
- Response includes page numbers and confidence indicators

**System Prompt Strategy:**
```
"Answer only based on provided context. If answer not found, say clearly.
Always cite specific page numbers and chunk references."
```

### 6. Source Citation

- Each answer includes "Sources Used" section
- Citations show:
  - Document name
  - Page number
  - Relevant excerpt
  - Relevance score

## 🎨 UI Components

### Landing Page
- Feature highlights with icons
- CTA buttons to app
- Social proof/stats
- Footer with links

### Main Dashboard
- **Sidebar**: Document list, upload button, chat history
- **Chat Area**: Conversation display with timestamps
- **Upload Zone**: Drag-and-drop file upload
- **Sources Panel**: Collapsible section showing cited sources
- **Document Info**: Title, upload date, chunk count

### Chat Interface
- Message bubbles for user and assistant
- Loading skeleton while processing
- Markdown rendering for formatted responses
- Quick action buttons for common queries

## 📊 Performance Considerations

- **Chunking**: 512-1024 token size balances context and search relevance
- **Top-K Retrieval**: Default 5 chunks (configurable)
- **Caching**: Recent queries and embeddings cached
- **Batch Processing**: Bulk embedding generation for uploads
- **Lazy Loading**: Document metadata loaded on demand

## 🔒 Security & Best Practices

- API keys stored in environment variables
- CORS configured for frontend domain only
- Input validation on all endpoints
- Rate limiting on upload endpoint
- File size limits enforced
- HTTPS in production
- SQL injection protection via Pydantic models

## 🧪 Testing & Demo

### Sample Queries for Testing

After uploading a technical document:
```
1. "What are the main key points in this document?"
2. "How does [specific concept] relate to [another concept]?"
3. "Summarize the methodology section."
4. "What data was collected and how?"
5. "What were the conclusions?"
```

### Running Tests

```bash
cd backend
pytest tests/ -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

## 🔧 Configuration

### Key Environment Variables

```env
# OpenAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo
EMBEDDING_MODEL=text-embedding-3-small

# Backend
BACKEND_URL=http://localhost:8000
ALLOWED_ORIGINS=http://localhost:3000

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=VectraMind

# Vector Store
VECTOR_DB_TYPE=chromadb  # chromadb or faiss
PERSIST_DIRECTORY=./data/chroma

# File Upload
MAX_FILE_SIZE=50000000  # 50MB
ALLOWED_EXTENSIONS=pdf

# RAG
TOP_K_CHUNKS=5
CHUNK_SIZE=1024
CHUNK_OVERLAP=256
MIN_RELEVANCE_SCORE=0.3
```

## 📈 Deployment

### Production Checklist

- [ ] Set strong OpenAI rate limits
- [ ] Configure HTTPS/SSL certificates
- [ ] Set up PostgreSQL for production scale
- [ ] Enable CORS only for production domain
- [ ] Configure logging and monitoring
- [ ] Set up backup strategy for vector DB
- [ ] Implement user authentication
- [ ] Configure CDN for frontend assets
- [ ] Set up CI/CD pipeline
- [ ] Monitor API usage and costs

### Docker Deployment

```bash
docker-compose up -d
```

## 🤝 Contributing

Contributions welcome! Please follow:
- TypeScript/Python typing conventions
- Existing code style
- Add tests for new features
- Update documentation

## 📝 License

MIT License - see LICENSE file

## 🙋 Support

For issues and questions:
- Check existing GitHub issues
- Review documentation in ARCHITECTURE.md
- Check backend/README.md for API details

## 👨‍💻 Author

Built as a portfolio project demonstrating:
- Modern full-stack development
- RAG/LLM integration
- React and FastAPI proficiency
- Production-grade architecture
- UI/UX design skills
