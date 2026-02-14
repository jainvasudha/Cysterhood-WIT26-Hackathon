# Cysterhood - PCOS RAG Application

## Overview
Cysterhood is an evidence-based, patient-friendly PCOS (Polycystic Ovary Syndrome) question-answering application. It uses a RAG (Retrieval-Augmented Generation) pipeline with LangChain and MiniMax to provide answers backed by research papers and patient articles. Chat history is persisted via Convex for cross-session access.

## Project Architecture
- **Framework**: Streamlit (Python)
- **AI/LLM**: LangChain + MiniMax (requires `MINIMAX_API_KEY`)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2, CPU-only)
- **Vector Store**: ChromaDB
- **Retrieval**: Hybrid search (BM25 + dense retrieval) with cross-encoder reranking
- **Chat Persistence**: Convex (Python client + Node.js backend functions)
- **Optional**: Bing Web Search fallback (requires `BING_API_KEY`)

## Key Files
- `app.py` - Main Streamlit application (UI + chat interface + auth pages)
- `query_rag.py` - RAG pipeline (retrievers, chain, reranking)
- `convex_client.py` - Python wrapper for Convex chat persistence + user auth
- `convex/schema.ts` - Convex database schema (chats + users tables)
- `convex/chats.ts` - Convex backend query/mutation functions (session + user-based)
- `convex/users.ts` - Convex user registration/login functions
- `pcos_papers_merged.csv` - Research papers dataset
- `all_patient_articles_text_only.json` - Patient articles dataset
- `.streamlit/config.toml` - Streamlit configuration (port 5000, theme)
- `requirements.txt` - Python dependencies

## Environment Variables
- `MINIMAX_API_KEY` (required) - MiniMax API key for MiniMax-Text-01 LLM (global platform: api.minimax.io)
- `CONVEX_URL` (required for persistence) - Convex deployment URL
- `BING_API_KEY` (optional) - For web search fallback

## Convex Integration
- Backend functions defined in `convex/` folder (TypeScript)
- Deploy with `npx convex dev --once --configure=new` to get CONVEX_URL
- Python client (`convex_client.py`) wraps all CRUD operations
- Chat history saves to Convex after each response, loads on session init
- Session-scoped persistence (UUID resets on browser refresh; true cross-session requires user auth)
- Falls back gracefully to in-memory session state if Convex is unavailable

## Running
- Streamlit runs on port 5000, bound to 0.0.0.0
- CPU-only PyTorch is used (no GPU required)
- Initial startup downloads embedding models (~90MB) and loads data

## Recent Changes
- 2026-02-14: Added optional authentication UI (login/register pages with "Continue as Guest" option)
- 2026-02-14: Added Convex auth backend (users table, register/login with bcrypt password hashing)
- 2026-02-14: User-based chat persistence (logged-in users get cross-session chat history)
- 2026-02-14: Sidebar shows user greeting + logout button when logged in
- 2026-02-14: Replaced LangChain MiniMaxChat wrapper with custom MiniMaxDirectChat class using OpenAI-compatible API (api.minimax.io/v1/chat/completions) with built-in retry logic for rate limiting
- 2026-02-14: Switched from abab6.5-chat model (China-only) to MiniMax-Text-01 model (global platform)
- 2026-02-14: Added Convex integration for persistent chat history
- 2026-02-14: Added delete chat functionality in sidebar
- 2026-02-14: Configured for Replit environment (port 5000, CPU-only torch, Python 3.11)
