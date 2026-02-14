# Cysterhood - PCOS RAG Application

<p align="center">
  <img src="assets/cysterhood_logo.png" alt="Cysterhood Logo" width="200"/>
</p>

An evidence-based, patient-friendly question-answering application for **Polycystic Ovary Syndrome (PCOS)**. Cysterhood uses a Retrieval-Augmented Generation (RAG) pipeline to provide answers backed by research papers and patient articles, with a gentle text-to-speech feature for accessibility.

## Demo 
#### Visit [Cysterhood](https://cysterhood-pcos-rag.replit.app/)


https://github.com/user-attachments/assets/692afe06-7606-4ff5-b8be-91bcd16dbe15



## Features

- **Hybrid Search**: Combines BM25 keyword search with dense vector retrieval (MMR) and cross-encoder reranking for accurate, relevant answers
- **Evidence-Based Answers**: Responses are grounded in research papers and patient-friendly articles, with source citations
- **Text-to-Speech**: "Read Aloud" button on every answer with a gentle female voice, auto-plays with progress controls
- **User Authentication**: Optional login/register system with guest mode available
- **Chat History**: Persistent chat history for logged-in users across sessions
- **Responsive UI**: Clean, purple-themed interface built with Streamlit

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Frontend | Streamlit |
| LLM | MiniMax-Text-01 (via LangChain) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector Store | ChromaDB |
| Retrieval | BM25 + MMR + Cross-Encoder Reranking |
| Text-to-Speech | MiniMax speech-02-hd API |
| Database | PostgreSQL |
| Auth | bcrypt password hashing |

## Project Structure

```
.
├── app.py                          # Main Streamlit application
├── query_rag.py                    # RAG pipeline (retrievers, chain, reranking)
├── convex_client.py                # Database client (PostgreSQL)
├── tts_service.py                  # Text-to-speech service
├── requirements.txt                # Python dependencies
├── pcos_papers_merged.csv          # Research papers dataset
├── all_patient_articles_text_only.json  # Patient articles dataset
├── chroma_pcos_db_semantic/        # Vector database (research papers)
├── chroma_patient_db/              # Vector database (patient articles)
├── assets/                         # Logo and images
└── .streamlit/config.toml          # Streamlit configuration
```

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL database

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `MINIMAX_API_KEY` | Yes | MiniMax API key for LLM and TTS |
| `MINIMAX_GROUP_ID` | Yes | MiniMax Group ID (found in your MiniMax account profile) |
| `DATABASE_URL` | Yes | PostgreSQL connection string |
| `BING_API_KEY` | No | Bing Web Search API key for web search fallback |

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/cysterhood.git
   cd cysterhood
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set environment variables:
   ```bash
   export MINIMAX_API_KEY="your-api-key"
   export MINIMAX_GROUP_ID="your-group-id"
   export DATABASE_URL="your-postgresql-url"
   ```

4. Run the application:
   ```bash
   streamlit run app.py --server.port 5000
   ```

## How It Works

1. **User asks a question** about PCOS
2. **Hybrid retrieval** searches both research papers and patient articles using BM25 (keyword) and dense vector search (semantic)
3. **Cross-encoder reranking** re-scores the top results for relevance
4. **MiniMax LLM** generates a patient-friendly answer grounded in the retrieved evidence
5. **Sources are cited** so users can verify the information
6. **Read Aloud** converts the answer to speech using MiniMax TTS for accessibility

## Database Schema

- **users**: User accounts with bcrypt-hashed passwords
- **chats**: Chat sessions with JSONB message history, linked to users

## License

This project is for educational and research purposes.
