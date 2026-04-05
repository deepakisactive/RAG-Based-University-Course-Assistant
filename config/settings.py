"""
config/settings.py
Central configuration loader — reads from .env and provides typed settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent.parent / ".env")

# ── API Keys ─────────────────────────────────────────────────
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
HUGGINGFACE_API_KEY: str = os.getenv("HUGGINGFACE_API_KEY", "")

# ── Embedding Models ─────────────────────────────────────────
EMBEDDING_MODELS = {
    "minilm": {
        "name": os.getenv("EMBEDDING_MODEL_1", "sentence-transformers/all-MiniLM-L6-v2"),
        "dim": int(os.getenv("EMBEDDING_DIMENSION_1", "384")),
        "label": "MiniLM-L6 (384d)",
    },
    "mpnet": {
        "name": os.getenv("EMBEDDING_MODEL_2", "sentence-transformers/all-mpnet-base-v2"),
        "dim": int(os.getenv("EMBEDDING_DIMENSION_2", "768")),
        "label": "MPNet-Base (768d)",
    },
}
ACTIVE_EMBEDDING_MODEL: str = "minilm"

# ── Chunking ─────────────────────────────────────────────────
CHUNK_SIZES = {
    "small":  int(os.getenv("CHUNK_SIZE_SMALL",  "256")),
    "medium": int(os.getenv("CHUNK_SIZE_MEDIUM", "512")),
    "large":  int(os.getenv("CHUNK_SIZE_LARGE",  "1024")),
}
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))
ACTIVE_CHUNK_SIZE: str = "medium"

# ── Vector DBs ───────────────────────────────────────────────
CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./data/chroma_db")
FAISS_INDEX_DIR: str    = os.getenv("FAISS_INDEX_DIR",    "./data/faiss_index")
ACTIVE_VECTORDB: str    = os.getenv("ACTIVE_VECTORDB",    "chroma")

# ── LLMs ─────────────────────────────────────────────────────
LLM_MODELS = {
    "llama3":  {"provider": "groq",   "model": "llama-3.1-8b-instant", "label": "LLaMA-3.1 8B (Groq)"},
    "gemma2":  {"provider": "groq",   "model": "gemma2-9b-it",          "label": "Gemma-2 9B (Groq)"},
    "gpt35":   {"provider": "openai", "model": "gpt-3.5-turbo",         "label": "GPT-3.5 Turbo"},
    "mixtral": {"provider": "groq",   "model": "mixtral-8x7b-32768",    "label": "Mixtral 8x7B (Groq)"},
}
ACTIVE_LLM: str        = os.getenv("ACTIVE_LLM", "groq")
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
LLM_MAX_TOKENS: int    = int(os.getenv("LLM_MAX_TOKENS", "1024"))

# ── Retrieval ────────────────────────────────────────────────
TOP_K_RESULTS: int          = int(os.getenv("TOP_K_RESULTS", "5"))
SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.3"))

# ── App ──────────────────────────────────────────────────────
APP_TITLE: str = os.getenv("APP_TITLE", "UniRAG — University Course Assistant")
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
DATA_DIR: str  = os.getenv("DATA_DIR", "./data/sample_docs")
