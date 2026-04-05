# 🎓 UniRAG — University Course Assistant

> **CS Assignment 1**: Retrieval-Augmented Generation for Domain-Specific Question Answering

A complete RAG system that answers university course questions by retrieving relevant passages from course documents and generating grounded answers using large language models.

---

## 📁 Project Structure

```
rag_university/
├── app.py                          ← 🎨 Main Streamlit dashboard
├── demo.py                         ← Quick demo (no API key needed)
├── run_experiments.py              ← Comparative experiment runner
├── requirements.txt
├── .env.example                    ← Copy to .env and add API keys
├── pytest.ini
│
├── config/
│   └── settings.py                 ← Central configuration
│
├── src/
│   ├── pipeline.py                 ← 🔧 Main RAG orchestrator
│   ├── ingestion/
│   │   ├── document_loader.py      ← PDF/DOCX/TXT/MD loading
│   │   └── chunker.py              ← Fixed/Sentence/Paragraph chunking
│   ├── embeddings/
│   │   └── embedder.py             ← HuggingFace sentence-transformers
│   ├── vectordb/
│   │   └── store.py                ← ChromaDB + FAISS backends
│   ├── retrieval/
│   │   └── retriever.py            ← Semantic search + MMR reranking
│   ├── generation/
│   │   └── llm.py                  ← Groq/OpenAI LLM generation
│   └── evaluation/
│       └── evaluator.py            ← Benchmarking & metrics
│
├── data/
│   └── sample_docs/                ← Pre-loaded university course notes
│       ├── CS401_Machine_Learning_Notes.md
│       ├── CS202_Data_Structures_Guide.md
│       ├── CS305_Database_Systems.md
│       ├── CS402_Software_Engineering.md
│       └── University_Academic_Policies.md
│
├── tests/
│   └── test_pipeline.py            ← Unit tests
│
├── outputs/                        ← Experiment results saved here
├── logs/                           ← Log files
└── .vscode/                        ← VS Code launch configs
```

---

## 🚀 Quick Start (VS Code)

### Prerequisites
- Python 3.10 or higher
- VS Code with Python extension
- Git (optional)

### Step 1 — Open in VS Code
```bash
# Extract the ZIP and open the folder
code rag_university
```

### Step 2 — Create virtual environment
```bash
# In VS Code terminal (Ctrl + `)
python -m venv .venv

# Activate it
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Configure environment
```bash
# Copy the example file
cp .env.example .env
```
Open `.env` and add your API key:
```
GROQ_API_KEY=your_key_here
```
> **Free Groq API key**: Sign up at https://console.groq.com — takes 2 minutes, no credit card.

### Step 5 — Run the app
```bash
streamlit run app.py
```
The dashboard opens at **http://localhost:8501**

---

## 🎮 Using the Dashboard

| Tab | What to do |
|-----|-----------|
| **📥 Ingest Documents** | Click "Ingest All Documents" to build the RAG index |
| **💬 Chat** | Ask questions — use quick-question buttons or type your own |
| **⚗️ Experiments** | Compare Config A vs Config B side by side |
| **📊 Analytics** | View latency charts, score histograms, query log |
| **ℹ️ About** | Architecture overview and tips |

### Sidebar Controls
Customize everything before ingesting:
- **Chunking**: strategy (sentence/fixed/paragraph) + size (256/512/1024)
- **Embedding**: MiniLM-L6 (fast) or MPNet-Base (accurate)
- **Vector DB**: ChromaDB (persistent) or FAISS (in-memory)
- **LLM**: LLaMA-3.1 8B, Gemma-2 9B, or Mixtral 8x7B
- **Retrieval**: Top-K, similarity threshold, MMR reranking

---

## 🔬 Running Experiments (CLI)

```bash
python run_experiments.py
```

This runs **Config A** (small chunks/MiniLM/ChromaDB/LLaMA) vs **Config B** (large chunks/MPNet/FAISS/Gemma) across 5 test questions.

Results saved to:
- `outputs/experiment_results.csv`
- `outputs/experiment_report.txt`

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

Or press **F5** in VS Code and select "▶ Run Tests".

---

## 📊 System Components

### 1. Document Ingestion (`src/ingestion/document_loader.py`)
- Supports PDF, DOCX, TXT, Markdown
- Extracts metadata (course, subject) from file paths
- Text cleaning and normalization

### 2. Text Chunking (`src/ingestion/chunker.py`)
| Strategy | Description | Best For |
|----------|-------------|---------|
| `sentence` | Splits on sentence boundaries | Course notes, Q&A |
| `fixed` | Sliding window on characters | PDFs, dense text |
| `paragraph` | Splits on blank lines | Structured documents |

Chunk sizes: **256** (small), **512** (medium), **1024** (large)

### 3. Embeddings (`src/embeddings/embedder.py`)
| Model | Dim | Speed | Accuracy |
|-------|-----|-------|---------|
| MiniLM-L6 | 384 | ⚡⚡⚡ | ★★★☆ |
| MPNet-Base | 768 | ⚡⚡ | ★★★★ |
| BGE-Small | 384 | ⚡⚡⚡ | ★★★★ |

### 4. Vector Databases (`src/vectordb/store.py`)
| Backend | Persistence | Speed | Use Case |
|---------|------------|-------|---------|
| ChromaDB | ✅ Disk | Fast | Production |
| FAISS | 🔄 Pickle | Fastest | Research |

### 5. LLMs (`src/generation/llm.py`)
| Model | Provider | Context | Best For |
|-------|---------|---------|---------|
| LLaMA-3.1 8B | Groq | 128K | General QA |
| Gemma-2 9B | Groq | 8K | Reasoning |
| Mixtral 8x7B | Groq | 32K | Long context |

---

## 📝 Adding Your Own Documents

1. Place your PDF/DOCX/TXT/MD files in `data/sample_docs/`
2. (Optional) Organize by course: `data/sample_docs/CS401/lecture1.pdf`
3. Click **Ingest All Documents** in the dashboard

---

## ⚙️ Configuration Reference (`.env`)

```bash
GROQ_API_KEY=your_key              # Required for real answers
EMBEDDING_MODEL_1=...              # HuggingFace model name
CHUNK_SIZE_MEDIUM=512              # Default chunk size
ACTIVE_VECTORDB=chroma             # chroma or faiss
LLM_MODEL_GROQ=llama-3.1-8b-instant
TOP_K_RESULTS=5
SIMILARITY_THRESHOLD=0.3
```

---

## 🧩 System Architecture

```
User Query
    │
    ▼
[Query Embedding]  ←── Sentence Transformer (MiniLM/MPNet)
    │
    ▼
[Vector Search]    ←── ChromaDB / FAISS
    │                   (cosine similarity)
    ▼
[Reranking]        ←── MMR diversity (optional)
    │
    ▼
[Prompt Assembly]  ←── Top-K chunks + metadata
    │
    ▼
[LLM Generation]   ←── Groq API (LLaMA / Gemma / Mixtral)
    │
    ▼
[Answer + Sources]
```

---

## 🛠️ Troubleshooting

**`ModuleNotFoundError`**: Run `pip install -r requirements.txt` in your virtual environment.

**`No documents found`**: Make sure files are in `data/sample_docs/` and have supported extensions (.md, .txt, .pdf, .docx).

**`Demo mode (no API key)`**: Add `GROQ_API_KEY=...` to your `.env` file. The system still works without it but returns template answers.

**ChromaDB version conflict**: Run `pip install chromadb==0.5.3 --force-reinstall`.

**Slow first ingestion**: The embedding model downloads on first run (~100MB). Subsequent runs are instant.

---

## 📚 References

- [Retrieval-Augmented Generation (RAG)](https://arxiv.org/abs/2005.11401) — Lewis et al., 2020
- [Sentence-BERT](https://arxiv.org/abs/1908.10084) — Reimers & Gurevych, 2019
- [ChromaDB Documentation](https://docs.trychroma.com)
- [FAISS](https://faiss.ai) — Facebook AI Similarity Search
- [Groq API](https://console.groq.com/docs) — Fast LLM inference

---

*Built for CS Assignment 1 — RAG for Domain-Specific Question Answering*
