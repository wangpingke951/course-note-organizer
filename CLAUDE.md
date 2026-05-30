# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

课程笔记自动整理系统 (Course Note Auto-Organizer) — an AI-powered desktop app for organizing class notes. Accepts multi-modal input (text, screenshots, URLs, files, voice), classifies content with BERT, generates embeddings for semantic search, and uses LLMs (DeepSeek, OpenAI, ZhipuAI, iFlytek, Baidu Wenxin) for intelligent note organization. Built as a FastAPI backend + Electron/React frontend.

## Commands

### Backend (`backend/`)

```bash
# Install
pip install -r requirements.txt

# Run (from backend/)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Tests
pytest tests/ -v --cov=. --cov-report=term-missing

# Lint (flake8)
flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics

# Type checking
mypy .

# Formatting
black .
```

### Frontend (`frontend/`)

```bash
npm install

# Browser dev mode (port 5173)
npm run dev

# Electron dev mode
npm run electron-dev

# Type check
npm run typecheck

# Lint
npm run lint
```

## Architecture

### Backend: Layered FastAPI

```
backend/
  main.py                    # FastAPI app, CORS, lifecycle, route registration
  core/                      # config.py (Pydantic Settings), security.py (JWT), exceptions.py, response.py
  api/v1/                    # Route handlers — one file per domain (auth, records, notes, parse, ai, search, organize, export, sync, tags, dashboard, classification)
  api/v1/dependencies.py     # FastAPI dependency injection (get_current_user)
  services/                  # Business logic layer
    ai_service.py            #   Prompt templates, RAG context building, streaming/non-streaming LLM calls
    classification_service.py#   Zero-shot BERT classification (7 categories), singleton model
    embedding_service.py     #   all-MiniLM-L6-v2 embeddings, LanceDB vector search, hybrid search, RAG
    parse_service.py         #   Multi-modal parsing: OCR (Tesseract+DeepSeek), URL (BeautifulSoup), files (PDF/DOCX/TXT), voice (Whisper/SpeechRecognition)
    note_service.py          #   Note CRUD with auto-classification
    record_service.py        #   Record CRUD with dedup and auto-embedding
    user_service.py          #   Auth, profile, preferences
  repositories/              # Data access layer (BaseRepository with generic CRUD, typed repos per model)
  database/                  # SQLAlchemy models (User, Record, Note, NoteRecord, Tag, SyncHistory, AIProcessingLog) + session.py
  vector_db/                 # LanceDB client wrapper for vector operations
  tests/                     # pytest (unit + integration)
```

All business endpoints are mounted at `/api/v1/`. The app auto-initializes the database on startup via the lifespan hook.

### Frontend: Electron + React

```
frontend/
  public/electron.js         # Electron main process (window, menus, IPC)
  public/preload.js          # Preload script
  src/
    App.tsx                  # Root: routes, theme, auto-login (hardcoded admin/admin for dev)
    services/api.ts          # Axios wrapper — all API calls defined here, includes SSE streaming support
    stores/appStore.ts       # Zustand store (dark mode, user state)
    types/index.ts           # All TypeScript interfaces (Record, Note, AIRequest, ParseResult, User, etc.)
    pages/                   # One directory per page (Home, Records, Notes, Tags, Sync, AIOrganize, NoteEditor, Settings)
    components/              # Shared components (Layout, MarkdownEditor, MultiModalInput, QuickAction)
```

### Key Data Flow

1. **Input** → ParseService (OCR/crawl/transcribe) → Record (SQLite) + Embedding (LanceDB)
2. **Classification** → ClassificationService (BERT cosine similarity against 7 category labels) → auto-tags on create
3. **AI Organize** → AIService fetches records, builds RAG context from LanceDB, assembles prompt from templates, streams LLM response → saves as Note
4. **Search** → EmbeddingService hybrid search (vector + text) → semantic results

### Configuration

All settings are in `backend/core/config.py` via Pydantic `BaseSettings`, loaded from `.env`. Key settings include LLM API keys, model paths, database paths, and cache TTL. Copy `backend/.env.example` to `backend/.env` to configure.

### Notable Implementation Details

- Only DeepSeek has a real API integration in ai_service.py; ZhipuAI, iFlytek, and Baidu Wenxin fall back to mock responses
- Embedding model falls back to a hash-based MockEmbeddingModel when local model files are absent
- The `get_db()` dependency in session.py auto-commits on success and rollbacks on exception — be aware of this in multi-step operations
- Frontend auto-login uses hardcoded credentials (`admin/admin`) in App.tsx for development convenience
