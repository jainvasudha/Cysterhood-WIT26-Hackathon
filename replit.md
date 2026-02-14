# Cysterhood - PCOS RAG Application

## Overview
Cysterhood is an evidence-based, patient-friendly PCOS (Polycystic Ovary Syndrome) question-answering application. It uses a RAG (Retrieval-Augmented Generation) pipeline with LangChain and MiniMax to provide answers backed by research papers and patient articles. Chat history and user auth are persisted via the built-in PostgreSQL database.

## Project Architecture
- **Framework**: Streamlit (Python)
- **AI/LLM**: LangChain + MiniMax (requires `MINIMAX_API_KEY`)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2, CPU-only)
- **Vector Store**: ChromaDB
- **Retrieval**: Hybrid search (BM25 + dense retrieval) with cross-encoder reranking
- **Chat Persistence**: PostgreSQL (built-in Replit database)
- **Auth**: PostgreSQL users table with bcrypt password hashing
- **Optional**: Bing Web Search fallback (requires `BING_API_KEY`)

## Key Files
- `app.py` - Main Streamlit application (UI + chat interface + auth pages)
- `query_rag.py` - RAG pipeline (retrievers, chain, reranking)
- `convex_client.py` - Database client for chat persistence + user auth (PostgreSQL)
- `tts_service.py` - Text-to-speech service using MiniMax speech-02-hd API
- `pcos_papers_merged.csv` - Research papers dataset
- `all_patient_articles_text_only.json` - Patient articles dataset
- `.streamlit/config.toml` - Streamlit configuration (port 5000, theme)
- `requirements.txt` - Python dependencies
- `convex/` - Legacy Convex backend files (not actively used; PostgreSQL replaced Convex)

## Database Schema (PostgreSQL)
- **users**: id (serial PK), username (unique), password_hash, display_name, created_at
- **chats**: id (serial PK), session_id, user_id (FK to users), title, messages (JSONB), created_at, updated_at

## Environment Variables
- `MINIMAX_API_KEY` (required) - MiniMax API key for MiniMax-Text-01 LLM (global platform: api.minimax.io)
- `DATABASE_URL` (auto-provided) - PostgreSQL connection string (built-in)
- `BING_API_KEY` (optional) - For web search fallback

## Auth & Chat Persistence
- Login is optional: users can "Continue as Guest" or create an account
- Logged-in users get cross-session chat history tied to their user ID
- Guest users get session-scoped chats (reset on browser refresh)
- Passwords are hashed with bcrypt
- Falls back gracefully to in-memory session state if DB is unavailable

## Running
- Streamlit runs on port 5000, bound to 0.0.0.0
- CPU-only PyTorch is used (no GPU required)
- Initial startup downloads embedding models (~90MB) and loads data

## Recent Changes
- 2026-02-14: Switched from Convex to built-in PostgreSQL for chat history and user auth
- 2026-02-14: Added optional authentication UI (login/register pages with "Continue as Guest" option)
- 2026-02-14: User-based chat persistence (logged-in users get cross-session chat history)
- 2026-02-14: Sidebar shows user greeting + logout button when logged in
- 2026-02-14: Replaced LangChain MiniMaxChat wrapper with custom MiniMaxDirectChat class using OpenAI-compatible API (api.minimax.io/v1/chat/completions) with built-in retry logic for rate limiting
- 2026-02-14: Switched from abab6.5-chat model (China-only) to MiniMax-Text-01 model (global platform)
- 2026-02-14: Added delete chat functionality in sidebar
- 2026-02-14: Configured for Replit environment (port 5000, CPU-only torch, Python 3.11)
- 2026-02-14: Added text-to-speech "Read Aloud" button on assistant messages using MiniMax speech-02-hd API
