# VectraMind - Complete Setup Guide

This guide walks through setting up VectraMind locally and deploying to production.

## ⚡ Quick Start (5 minutes)

### Prerequisites
- Node.js 18+
- Python 3.9+
- OpenAI API key: https://platform.openai.com/api-keys

### 1. Clone & Setup Environment

```bash
# Navigate to project
cd Paper-mind

# Copy env template
cp .env.example .env.local

# Edit and add your OpenAI API key
nano .env.local
```

### 2. Start Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env with OpenAI key
nano .env

# Run server
uvicorn app.main:app --reload --port 8000
```

Backend is running at http://localhost:8000

### 3. Start Frontend (in new terminal)

```bash
cd frontend

# Install dependencies
npm install

# Run dev server
npm run dev
```

Frontend is running at http://localhost:3000

### 4. Open Application

Visit http://localhost:3000 and start uploading PDFs!

## 🐳 Docker Setup (Alternative)

### Prerequisites
- Docker and Docker Compose installed

### Run with Docker

```bash
# Set environment variables
export OPENAI_API_KEY=sk-your-key-here

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Access:
- Frontend: http://localhost:3000
- API: http://localhost:8000/api/docs

## 📋 Detailed Backend Setup

### Install Backend Dependencies

```bash
cd backend

# Python 3.9+
python --version  # Verify version

# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows PowerShell:
.\venv\Scripts\Activate.ps1
# On Windows Command Prompt:
venv\Scripts\activate.bat

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

### Configure Backend

```bash
# Copy example env
cp .env.example .env

# Edit .env with your settings
nano .env  # or use your editor
```

Key variables to set:
```env
OPENAI_API_KEY=sk-your-actual-key-here
OPENAI_MODEL=gpt-4-turbo
EMBEDDING_MODEL=text-embedding-3-small
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

### Run Backend

```bash
# Development mode (auto-reload)
uvicorn app.main:app --reload --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### API Documentation

After starting, visit:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

### Test Backend

```bash
# Health check
curl http://localhost:8000/api/health

# Upload test PDF
curl -X POST -F "file=@test.pdf" http://localhost:8000/api/upload

# List documents
curl http://localhost:8000/api/documents
```

## 📋 Detailed Frontend Setup

### Install Frontend Dependencies

```bash
cd frontend

# Check Node version (18+)
node --version
npm --version

# Install packages
npm install

# Verify installation
npm list react next
```

### Configure Frontend

```bash
# Copy example env
cp .env.example .env.local

# Edit .env.local
nano .env.local  # or use your editor
```

Key variables:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_NAME=VectraMind
```

### Run Frontend

```bash
# Development mode
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Type checking
npm run type-check
```

Access at http://localhost:3000

### Frontend Tips

- **Hot reload**: Changes save automatically in dev mode
- **Clear cache**: `rm -rf .next` then `npm run dev`
- **Type errors**: Run `npm run type-check` to find issues

## 🧪 Testing the Application

### Test Upload

1. Go to http://localhost:3000/dashboard
2. Drag a PDF into the upload zone
3. Wait for processing
4. Document appears in sidebar

### Test Chat

1. Click document in sidebar
2. Type a question in the chat input
3. Send and wait for response
4. Check sources panel for citations

### Sample Test Questions

```
"What is the main topic of this document?"
"Summarize the key findings."
"What data was collected?"
"Explain the methodology."
```

### Test with Sample PDF

Using a test PDF:
```bash
# Create a simple test PDF (macOS/Linux)
echo "This is a test document about AI. AI is transforming industries. \
Machine learning enables automation." > test.txt
python -c "
import subprocess
from reportlab.pdfgen import canvas
c = canvas.Canvas('test.pdf')
c.drawString(100, 750, 'Test Document: AI Overview')
c.drawString(100, 700, 'This is a test document about AI.')
c.drawString(100, 650, 'AI is transforming industries worldwide.')
c.drawString(100, 600, 'Machine learning enables powerful automation.')
c.save()
"
```

## 🚀 Production Deployment

### Prepare for Production

1. **Update Environment Variables**
   - Set real OpenAI API key
   - Update CORS_ALLOWED_ORIGINS
   - Use PostgreSQL instead of SQLite
   - Enable HTTPS

2. **Backend Production**
   ```bash
   # Build and push Docker image
   docker build -t your-repo/vectramind-api:latest ./backend
   docker push your-repo/vectramind-api:latest

   # Or deploy to Railway/Heroku:
   # Follow their guides for Python FastAPI
   ```

3. **Frontend Production**
   ```bash
   # Build static export
   npm run build

   # Or deploy to Vercel:
   npm i -g vercel
   vercel deploy
   ```

4. **Database**
   - For production scale, use PostgreSQL:
   ```bash
   # Install PostgreSQL
   # Create database
   createdb vectramind

   # Update DATABASE_URL
   DATABASE_URL=postgresql://user:password@host:5432/vectramind
   ```

### Deployment Platforms

#### Vercel (Frontend)
```bash
# Sign up at vercel.com
# Connect GitHub repo
# Deploy from dashboard or:
npm i -g vercel
vercel
```

#### Railway (Backend + DB)
```bash
# Sign up at railway.app
# Create new project
# Add Python service
# Connect to GitHub
```

#### Docker Hub (Both)
```bash
# Push images
docker tag vectramind-api:latest user/vectramind-api:latest
docker push user/vectramind-api:latest

docker tag vectramind-frontend:latest user/vectramind-frontend:latest
docker push user/vectramind-frontend:latest
```

### Environment Setup for Production

Create `.env` for backend:
```env
OPENAI_API_KEY=sk-prod-key-here
DATABASE_URL=postgresql://user:pass@host:5432/vectramind
CORS_ALLOWED_ORIGINS=https://vectramind.com
LOG_LEVEL=WARNING
```

Create `.env.production` for frontend:
```env
NEXT_PUBLIC_API_URL=https://api.vectramind.com
NEXT_PUBLIC_APP_NAME=VectraMind
```

## 🔧 Troubleshooting

### Backend Issues

**ModuleNotFoundError: No module named 'fastapi'**
```bash
# Make sure venv is activated
source venv/bin/activate
# Reinstall requirements
pip install -r requirements.txt
```

**OPENAI_API_KEY not found**
```bash
# Check .env exists and has valid key
cat .env | grep OPENAI_API_KEY
# Make sure no spaces or quotes around key
```

**Port 8000 already in use**
```bash
# Find process using port
lsof -i :8000  # macOS/Linux
netstat -ano | findstr :8000  # Windows

# Kill process or use different port
uvicorn app.main:app --port 8001
```

### Frontend Issues

**Module not found errors**
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

**API connection refused**
```bash
# Ensure backend is running
curl http://localhost:8000/api/health

# Check NEXT_PUBLIC_API_URL in .env.local
cat .env.local
```

**Port 3000 already in use**
```bash
# Use different port
npm run dev -- -p 3001
```

### Common Issues

| Issue | Solution |
|-------|----------|
| PDF not uploading | Check max file size (50MB default) and PDF format |
| No chat responses | Verify OpenAI API key and account has credits |
| Slow performance | Reduce chunk size, reduce top_k results |
| Memory issues | Use smaller embedding model or chunk text smaller |

## 📚 Architecture Overview

```
User Browser
    ↓
Next.js Frontend (http://localhost:3000)
    ↓ HTTP/JSON API calls
FastAPI Backend (http://localhost:8000)
    ├─ PDF Processor (extract text)
    ├─ Text Chunker (segment & overlap)
    ├─ Embeddings (OpenAI API)
    ├─ Vector DB (ChromaDB)
    └─ RAG Engine (retrieve & answer)
    ↓
OpenAI API (gpt-4-turbo + embeddings)
    ↓
LLM Response ← Chat Answer with Sources
```

## 📖 File Structure Reference

```
Paper-mind/
├── README.md              ← Start here
├── ARCHITECTURE.md        ← Technical details
├── .env.example          ← Env template
├── docker-compose.yml    ← Docker setup
│
├── backend/
│   ├── app/
│   │   ├── main.py                  ← Entry point
│   │   ├── config.py                ← Settings
│   │   ├── models.py                ← Data types
│   │   ├── api/                     ← Endpoints
│   │   │   ├── upload.py
│   │   │   ├── documents.py
│   │   │   └── chat.py
│   │   ├── services/                ← Business logic
│   │   │   ├── pdf_processor.py
│   │   │   ├── chunker.py
│   │   │   ├── embedder.py
│   │   │   ├── vector_store.py
│   │   │   ├── retriever.py
│   │   │   └── llm.py
│   │   └── utils/
│   ├── requirements.txt              ← Dependencies
│   ├── .env.example
│   ├── Dockerfile
│   └── README.md
│
└── frontend/
    ├── app/
    │   ├── layout.tsx               ← Root layout
    │   ├── page.tsx                 ← Landing
    │   ├── dashboard/               ← Dashboard pages
    │   ├── providers.tsx            ← Config providers
    │   └── api/
    ├── components/                  ← UI components
    ├── lib/                         ← Utilities
    │   ├── api.ts                   ← API client
    │   ├── hooks.ts                 ← React hooks
    │   └── store.ts                 ← State
    ├── styles/
    │   └── globals.css
    ├── package.json
    ├── tsconfig.json
    ├── .env.example
    └── README.md
```

## 🚢 Deployment Checklist

- [ ] Backend running on production server
- [ ] Frontend built and deployed
- [ ] Environment variables configured
- [ ] Database migrated (if using PostgreSQL)
- [ ] HTTPS certificates installed
- [ ] CORS configured for production domain
- [ ] API rate limiting enabled
- [ ] Error logging configured
- [ ] Monitoring set up
- [ ] Backup strategy in place
- [ ] Documentation updated

## 📞 Support

For issues:
1. Check logs: `npm run dev` or `uvicorn app.main:app --reload`
2. Review ARCHITECTURE.md for technical details
3. Check backend/README.md and frontend/README.md
4. Verify OpenAI API key and credentials
5. Ensure ports 3000 and 8000 are available

## 🎉 Next Steps

After setup:
1. Upload some PDF documents
2. Test chat with different questions
3. Explore the UI and features
4. Read ARCHITECTURE.md for deep dive
5. Customize colors/branding in tailwind.config.js
6. Deploy to production when ready

Happy chatting with your PDFs! 🚀
