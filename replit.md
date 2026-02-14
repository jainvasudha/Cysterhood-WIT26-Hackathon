# Cysterhood - PCOS RAG Application

## Overview
Cysterhood is an evidence-based, patient-friendly PCOS (Polycystic Ovary Syndrome) question-answering application. It uses a RAG (Retrieval-Augmented Generation) pipeline with LangChain and Anthropic's Claude to provide answers backed by research papers and patient articles.

## Project Architecture
- **Framework**: Streamlit (Python)
- **AI/LLM**: LangChain + MiniMax (requires `MINIMAX_API_KEY`)
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2, CPU-only)
- **Vector Store**: ChromaDB
- **Retrieval**: Hybrid search (BM25 + dense retrieval) with cross-encoder reranking
- **Optional**: Bing Web Search fallback (requires `BING_API_KEY`)

## Key Files
- `app.py` - Main Streamlit application (UI + chat interface)
- `query_rag.py` - RAG pipeline (retrievers, chain, reranking)
- `pcos_papers_merged.csv` - Research papers dataset
- `all_patient_articles_text_only.json` - Patient articles dataset
- `.streamlit/config.toml` - Streamlit configuration (port 5000, theme)
- `requirements.txt` - Python dependencies

## Environment Variables
- `MINIMAX_API_KEY` (required) - MiniMax API key for abab6.5-chat LLM
- `MINIMAX_GROUP_ID` (required) - 2022428668898316500
- `BING_API_KEY` (optional) - For web search fallback

## Running
- Streamlit runs on port 5000, bound to 0.0.0.0
- CPU-only PyTorch is used (no GPU required)
- Initial startup downloads embedding models (~90MB) and loads data

## Recent Changes
- 2026-02-14: Configured for Replit environment (port 5000, CPU-only torch, Python 3.11)
