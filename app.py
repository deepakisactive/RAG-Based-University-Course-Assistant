"""
app.py
UniRAG — University Course Assistant
Streamlit dashboard with attractive UI, chat interface, and experiment tracking.
Run: streamlit run app.py
"""

import os
import sys
import time
import logging
import hashlib
from pathlib import Path
from datetime import datetime

# ── path setup ────────────────────────────────────────────────
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# ── Page config (MUST be first Streamlit call) ────────────────
st.set_page_config(
    page_title="UniRAG — Course Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Logging ───────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger("UniRAG")

# ── Custom CSS ────────────────────────────────────────────────
st.markdown(
    """
<style>
/* ── Global ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* ── Header gradient ── */
.hero-header {
    background: linear-gradient(135deg, #1e3a5f 0%, #2d6a9f 50%, #1a8fe3 100%);
    padding: 2.5rem 2rem;
    border-radius: 16px;
    margin-bottom: 2rem;
    text-align: center;
    box-shadow: 0 8px 32px rgba(30, 58, 95, 0.3);
}
.hero-header h1 {
    color: white;
    font-size: 2.4rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: -0.5px;
}
.hero-header p {
    color: rgba(255,255,255,0.85);
    font-size: 1.05rem;
    margin: 0.5rem 0 0 0;
}

/* ── Metric cards ── */
.metric-card {
    background: white;
    border: 1px solid #e8edf5;
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    text-align: center;
    box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    transition: transform 0.15s;
}
.metric-card:hover { transform: translateY(-2px); }
.metric-card .metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: #1e3a5f;
    line-height: 1;
}
.metric-card .metric-label {
    font-size: 0.78rem;
    color: #7a8ba5;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-top: 6px;
}
.metric-card .metric-icon {
    font-size: 1.5rem;
    margin-bottom: 8px;
}

/* ── Chat messages ── */
.chat-container {
    max-height: 520px;
    overflow-y: auto;
    padding: 1rem;
    border: 1px solid #e8edf5;
    border-radius: 12px;
    background: #fafbfd;
}
.chat-user {
    background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
    color: white;
    padding: 0.8rem 1.2rem;
    border-radius: 18px 18px 4px 18px;
    margin: 0.5rem 0 0.5rem 20%;
    font-size: 0.92rem;
    box-shadow: 0 2px 8px rgba(30,58,95,0.2);
}
.chat-assistant {
    background: white;
    border: 1px solid #e8edf5;
    color: #1a2333;
    padding: 0.8rem 1.2rem;
    border-radius: 4px 18px 18px 18px;
    margin: 0.5rem 20% 0.5rem 0;
    font-size: 0.92rem;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
    line-height: 1.6;
}
.chat-meta {
    font-size: 0.72rem;
    color: #a0aab8;
    margin-top: 4px;
    padding: 0 4px;
}

/* ── Source card ── */
.source-card {
    background: #f0f7ff;
    border-left: 3px solid #1a8fe3;
    border-radius: 0 8px 8px 0;
    padding: 0.6rem 1rem;
    margin: 0.3rem 0;
    font-size: 0.83rem;
}
.source-card .score-badge {
    background: #1e3a5f;
    color: white;
    padding: 1px 6px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
}

/* ── Config panel ── */
.config-section {
    background: white;
    border: 1px solid #e8edf5;
    border-radius: 12px;
    padding: 1.2rem;
    margin-bottom: 1rem;
}
.config-section h4 {
    color: #1e3a5f;
    font-size: 0.9rem;
    font-weight: 600;
    margin: 0 0 0.8rem 0;
    border-bottom: 1px solid #f0f4f8;
    padding-bottom: 6px;
}

/* ── Status badges ── */
.badge-ready { background:#d4edda; color:#155724; padding:3px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }
.badge-notready { background:#f8d7da; color:#721c24; padding:3px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }
.badge-info { background:#d1ecf1; color:#0c5460; padding:3px 10px; border-radius:20px; font-size:0.78rem; font-weight:600; }

/* ── Section headers ── */
.section-header {
    color: #1e3a5f;
    font-weight: 600;
    font-size: 1.1rem;
    padding: 0.3rem 0;
    border-bottom: 2px solid #1a8fe3;
    margin-bottom: 1rem;
}

/* ── Tab styling ── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 8px 20px;
    font-weight: 500;
}

/* ══════════════════════════════════════════
   SIDEBAR — Full Redesign
   ══════════════════════════════════════════ */

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f1c2e 0%, #152338 60%, #0f1c2e 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}

/* Remove default padding so our custom sections flush correctly */
[data-testid="stSidebar"] > div:first-child {
    padding: 0;
}
[data-testid="stSidebarContent"] {
    padding: 0 !important;
}

/* ── Sidebar logo block ── */
.sb-logo {
    padding: 1.8rem 1.2rem 1.4rem;
    text-align: center;
    background: linear-gradient(160deg, #1a3a5c 0%, #0f2442 100%);
    border-bottom: 1px solid rgba(255,255,255,0.07);
    position: relative;
    overflow: hidden;
}
.sb-logo::before {
    content: '';
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at 50% -20%, rgba(30,144,255,0.18) 0%, transparent 70%);
}
.sb-logo-icon {
    font-size: 2.8rem;
    display: block;
    filter: drop-shadow(0 4px 12px rgba(30,144,255,0.4));
    position: relative;
}
.sb-logo-name {
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.3px;
    color: #ffffff;
    position: relative;
    margin-top: 0.3rem;
}
.sb-logo-name span {
    background: linear-gradient(90deg, #5eadff, #a78bfa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.sb-logo-sub {
    font-size: 0.72rem;
    color: rgba(255,255,255,0.45);
    letter-spacing: 0.6px;
    text-transform: uppercase;
    position: relative;
    margin-top: 0.2rem;
}
.sb-version-pill {
    display: inline-block;
    background: rgba(94,173,255,0.12);
    border: 1px solid rgba(94,173,255,0.25);
    color: #5eadff;
    font-size: 0.62rem;
    font-weight: 700;
    letter-spacing: 0.8px;
    padding: 2px 8px;
    border-radius: 999px;
    margin-top: 0.5rem;
    position: relative;
}

/* ── Section wrapper (replaces expander) ── */
.sb-section {
    margin: 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
}

/* ── Sidebar expanders — styled dark ── */
[data-testid="stSidebar"] .streamlit-expanderHeader {
    background: transparent !important;
    color: rgba(255,255,255,0.75) !important;
    font-size: 0.83rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.2px;
    padding: 0.75rem 1.2rem !important;
    border-radius: 0 !important;
    border-bottom: 1px solid rgba(255,255,255,0.04) !important;
    transition: background 0.15s, color 0.15s;
}
[data-testid="stSidebar"] .streamlit-expanderHeader:hover {
    background: rgba(94,173,255,0.07) !important;
    color: #ffffff !important;
}
[data-testid="stSidebar"] .streamlit-expanderHeader svg {
    fill: rgba(255,255,255,0.4) !important;
}
[data-testid="stSidebar"] .streamlit-expanderContent {
    background: rgba(0,0,0,0.18) !important;
    padding: 0.8rem 1.2rem !important;
    border-bottom: 1px solid rgba(255,255,255,0.04);
}

/* ── All sidebar text ── */
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] .stMarkdown span,
[data-testid="stSidebar"] .stCaption,
[data-testid="stSidebar"] small {
    color: rgba(255,255,255,0.6) !important;
    font-size: 0.8rem !important;
}
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stSlider label,
[data-testid="stSidebar"] .stRadio label,
[data-testid="stSidebar"] .stTextInput label {
    color: rgba(255,255,255,0.5) !important;
    font-size: 0.76rem !important;
    font-weight: 500 !important;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

/* ── Sidebar inputs ── */
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #fff !important;
    border-radius: 7px !important;
}
[data-testid="stSidebar"] input::placeholder { color: rgba(255,255,255,0.3) !important; }
[data-testid="stSidebar"] input[type="password"] { color: #5eadff !important; letter-spacing: 3px; }

/* ── Slider track ── */
[data-testid="stSidebar"] .stSlider [data-baseweb="slider"] div[role="slider"] {
    background: #5eadff !important;
    border: 2px solid #fff !important;
}

/* ── Radio ── */
[data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
    text-transform: none !important;
    letter-spacing: 0 !important;
    color: rgba(255,255,255,0.65) !important;
}

/* ── Sidebar divider ── */
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.06) !important;
    margin: 0.4rem 0 !important;
}

/* ── Status block ── */
.sb-status {
    margin: 0;
    padding: 1rem 1.2rem 1.4rem;
}
.sb-status-title {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.3);
    margin-bottom: 0.7rem;
}
.sb-status-ready {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(34,197,94,0.1);
    border: 1px solid rgba(34,197,94,0.25);
    border-radius: 8px;
    padding: 0.55rem 0.85rem;
    color: #4ade80;
    font-size: 0.78rem;
    font-weight: 600;
}
.sb-status-notready {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(251,146,60,0.1);
    border: 1px solid rgba(251,146,60,0.25);
    border-radius: 8px;
    padding: 0.55rem 0.85rem;
    color: #fb923c;
    font-size: 0.78rem;
    font-weight: 600;
}
.sb-stat-row {
    display: flex;
    gap: 0.5rem;
    margin-top: 0.6rem;
}
.sb-stat {
    flex: 1;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 8px;
    padding: 0.5rem 0.4rem;
    text-align: center;
}
.sb-stat-val {
    font-size: 1.1rem;
    font-weight: 700;
    color: #5eadff;
    line-height: 1;
}
.sb-stat-lbl {
    font-size: 0.6rem;
    color: rgba(255,255,255,0.35);
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-top: 3px;
}
.sb-footer {
    padding: 0.8rem 1.2rem;
    border-top: 1px solid rgba(255,255,255,0.05);
    font-size: 0.62rem;
    color: rgba(255,255,255,0.2);
    text-align: center;
    letter-spacing: 0.3px;
}

/* Badge overrides inside sidebar */
[data-testid="stSidebar"] .badge-ready {
    background: rgba(34,197,94,0.15);
    color: #4ade80;
    border: 1px solid rgba(34,197,94,0.3);
    border-radius: 6px;
}
[data-testid="stSidebar"] .badge-info {
    background: rgba(94,173,255,0.12);
    color: #5eadff;
    border: 1px solid rgba(94,173,255,0.25);
    border-radius: 6px;
    font-size: 0.72rem;
    padding: 3px 9px;
}

/* ── Buttons ── */
.stButton > button {
    background: linear-gradient(135deg, #1e3a5f, #2d6a9f);
    color: white;
    border: none;
    border-radius: 8px;
    font-weight: 500;
    padding: 0.5rem 1.5rem;
    transition: opacity 0.15s;
}
.stButton > button:hover {
    opacity: 0.9;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    font-weight: 500;
    color: #1e3a5f;
}
</style>
""",
    unsafe_allow_html=True,
)


# ══════════════════════════════════════════════════════════════
#  Session State Initialization
# ══════════════════════════════════════════════════════════════


def init_state():
    defaults = {
        "pipeline": None,
        "pipeline_ready": False,
        "chat_history": [],
        "ingest_stats": {},
        "query_log": [],
        "experiments": [],
        "active_config": "Config A",
        "total_queries": 0,
        "avg_latency": 0.0,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_state()


# ══════════════════════════════════════════════════════════════
#  Pipeline Helpers
# ══════════════════════════════════════════════════════════════


@st.cache_resource(show_spinner=False)
def load_pipeline(config_hash: str, cfg_dict: dict):
    """Build and return a RAGPipeline (cached by config hash)."""
    try:
        from src.pipeline import RAGPipeline, RAGConfig

        cfg = RAGConfig(**cfg_dict)
        pipeline = RAGPipeline(cfg)
        return pipeline
    except Exception as e:
        logger.error(f"Pipeline build error: {e}")
        return None


def get_config_dict(cfg_label: str) -> dict:
    s = st.session_state
    return {
        "chunk_size": s.get("chunk_size", 512),
        "chunk_overlap": s.get("chunk_overlap", 50),
        "chunk_strategy": s.get("chunk_strategy", "sentence"),
        "embedding_key": s.get("embedding_key", "minilm"),
        "vectordb_backend": s.get("vectordb_backend", "chroma"),
        "top_k": s.get("top_k", 5),
        "similarity_threshold": s.get("sim_threshold", 0.2),
        "use_mmr": s.get("use_mmr", False),
        "llm_provider": s.get("llm_provider", "groq"),
        "llm_model": s.get("llm_model", "llama-3.1-8b-instant"),
        "llm_api_key": s.get("groq_api_key", os.getenv("GROQ_API_KEY", "")),
        "temperature": s.get("temperature", 0.1),
        "max_tokens": s.get("max_tokens", 1024),
        "config_label": cfg_label,
    }


# ══════════════════════════════════════════════════════════════
#  Sidebar
# ══════════════════════════════════════════════════════════════

with st.sidebar:

    # ── Logo / Brand header ───────────────────────────────────
    st.markdown(
        """
    <div class="sb-logo">
        <span class="sb-logo-icon">🎓</span>
        <div class="sb-logo-name">Uni<span>RAG</span></div>
        <div class="sb-logo-sub">University Course Assistant</div>
        <div class="sb-version-pill">v1.0 · RAG SYSTEM</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # ── API Key ───────────────────────────────────────────────
    with st.expander("🔑  API Configuration", expanded=True):
        groq_key = st.text_input(
            "Groq API Key",
            value=os.getenv("GROQ_API_KEY", ""),
            type="password",
            help="Get free key at console.groq.com",
            key="groq_api_key",
        )
        if groq_key:
            st.markdown(
                '<span class="badge-ready">✓ Key configured</span>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="badge-info">⚡ Demo mode (no key)</span>',
                unsafe_allow_html=True,
            )

    # ── Chunking ──────────────────────────────────────────────
    with st.expander("✂️  Chunking Strategy"):
        st.selectbox(
            "Strategy",
            ["sentence", "fixed", "paragraph"],
            key="chunk_strategy",
            help="How documents are split into chunks",
        )
        st.select_slider(
            "Chunk Size (chars)",
            options=[256, 512, 1024],
            value=512,
            key="chunk_size",
        )
        st.slider("Overlap", 0, 200, 50, key="chunk_overlap")

    # ── Embeddings ────────────────────────────────────────────
    with st.expander("🧠  Embedding Model"):
        st.selectbox(
            "Model",
            options=["minilm", "mpnet", "bge_small"],
            format_func=lambda x: {
                "minilm": "MiniLM-L6 (384d, fast)",
                "mpnet": "MPNet-Base (768d, accurate)",
                "bge_small": "BGE-Small (384d)",
            }[x],
            key="embedding_key",
        )

    # ── Vector DB ─────────────────────────────────────────────
    with st.expander("🗄️  Vector Database"):
        st.radio(
            "Backend",
            ["chroma", "faiss"],
            key="vectordb_backend",
            format_func=lambda x: (
                "ChromaDB  (persistent)" if x == "chroma" else "FAISS  (in-memory)"
            ),
        )

    # ── LLM ──────────────────────────────────────────────────
    with st.expander("🤖  Language Model"):
        provider = st.selectbox("Provider", ["groq", "openai"], key="llm_provider")
        if provider == "groq":
            st.selectbox(
                "Model",
                ["llama-3.1-8b-instant", "gemma2-9b-it", "mixtral-8x7b-32768"],
                format_func=lambda x: {
                    "llama-3.1-8b-instant": "LLaMA-3.1 8B",
                    "gemma2-9b-it": "Gemma-2 9B",
                    "mixtral-8x7b-32768": "Mixtral 8x7B",
                }[x],
                key="llm_model",
            )
        else:
            st.selectbox("Model", ["gpt-3.5-turbo", "gpt-4o-mini"], key="llm_model")
        st.slider("Temperature", 0.0, 1.0, 0.1, 0.05, key="temperature")
        st.slider("Max Tokens", 256, 2048, 1024, 64, key="max_tokens")

    # ── Retrieval ─────────────────────────────────────────────
    with st.expander("🔍  Retrieval Settings"):
        st.slider("Top-K Results", 1, 10, 5, key="top_k")
        st.slider("Similarity Threshold", 0.0, 1.0, 0.2, 0.05, key="sim_threshold")
        st.toggle(
            "MMR Diversity Reranking",
            key="use_mmr",
            help="Maximal Marginal Relevance for diverse results",
        )

    # ── System Status ─────────────────────────────────────────
    stats = st.session_state.ingest_stats
    docs = stats.get("documents", 0)
    chunks = stats.get("chunks", 0)
    queries = st.session_state.total_queries

    if st.session_state.pipeline_ready:
        status_html = '<div class="sb-status-ready">✅ &nbsp;Pipeline Ready</div>'
    else:
        status_html = '<div class="sb-status-notready">⚠️ &nbsp;Not yet ingested</div>'

    st.markdown(
        f"""
    <div class="sb-status">
        <div class="sb-status-title">System Status</div>
        {status_html}
        <div class="sb-stat-row">
            <div class="sb-stat">
                <div class="sb-stat-val">{docs}</div>
                <div class="sb-stat-lbl">Docs</div>
            </div>
            <div class="sb-stat">
                <div class="sb-stat-val">{chunks}</div>
                <div class="sb-stat-lbl">Chunks</div>
            </div>
            <div class="sb-stat">
                <div class="sb-stat-val">{queries}</div>
                <div class="sb-stat-lbl">Queries</div>
            </div>
        </div>
    </div>
    <div class="sb-footer">UniRAG · RAG for University Courses</div>
    """,
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════════
#  Main Area
# ══════════════════════════════════════════════════════════════

# Hero header
st.markdown(
    """
<div class="hero-header">
    <h1>🎓 UniRAG — University Course Assistant</h1>
    <p>Retrieval-Augmented Generation for intelligent university course Q&A</p>
</div>
""",
    unsafe_allow_html=True,
)

# Tabs
tab_chat, tab_ingest, tab_experiments, tab_analytics, tab_about = st.tabs(
    [
        "💬 Chat",
        "📥 Ingest Documents",
        "⚗️ Experiments",
        "📊 Analytics",
        "ℹ️ About",
    ]
)


# ══════════════════════════════════════════════════════════════
#  TAB 1: Chat
# ══════════════════════════════════════════════════════════════

with tab_chat:
    col_chat, col_sources = st.columns([3, 2])

    with col_chat:
        st.markdown(
            '<div class="section-header">💬 Ask Your Course Question</div>',
            unsafe_allow_html=True,
        )

        # Chat history display
        chat_html = '<div class="chat-container">'
        if not st.session_state.chat_history:
            chat_html += """
            <div style='text-align:center; color:#a0aab8; padding:3rem 1rem;'>
                <div style='font-size:3rem;'>🎓</div>
                <div style='font-weight:500; margin-top:0.5rem;'>Ask me anything about your courses!</div>
                <div style='font-size:0.85rem; margin-top:0.3rem;'>Ingest documents first, then start chatting.</div>
            </div>
            """
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                chat_html += f'<div class="chat-user">{msg["content"]}</div>'
                chat_html += f'<div class="chat-meta" style="text-align:right;">{msg.get("time","")}</div>'
            else:
                answer = msg["content"].replace("\n", "<br>")
                chat_html += f'<div class="chat-assistant">{answer}</div>'
                meta = f'🤖 {msg.get("model","?")} | ⏱ {msg.get("latency","?")}s | 📄 {msg.get("chunks","?")} chunks'
                chat_html += f'<div class="chat-meta">{meta}</div>'
        chat_html += "</div>"
        st.markdown(chat_html, unsafe_allow_html=True)

        # Input area
        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns([5, 1])
        with c1:
            user_input = st.text_input(
                "Your question",
                placeholder="e.g. What is overfitting in machine learning?",
                label_visibility="collapsed",
                key="user_question",
            )
        with c2:
            send_btn = st.button("Send ➤", use_container_width=True)

        # Quick questions
        st.caption("💡 Quick questions:")
        qcols = st.columns(3)
        quick_qs = [
            "What is overfitting?",
            "Explain BST operations",
            "What are ACID properties?",
            "When is the ML assignment due?",
            "What sorting algorithm is fastest?",
            "Explain database normalization",
        ]
        for i, qq in enumerate(quick_qs):
            if qcols[i % 3].button(qq, key=f"qq_{i}", use_container_width=True):
                user_input = qq
                send_btn = True

        # ── Process query ─────────────────────────────────────
        if send_btn and user_input:
            if not st.session_state.pipeline_ready:
                st.warning(
                    "⚠️ Please ingest documents first using the **Ingest Documents** tab."
                )
            else:
                with st.spinner("🔍 Searching knowledge base…"):
                    try:
                        pipeline = st.session_state.pipeline
                        result = pipeline.query(user_input)

                        # Store in chat history
                        ts = datetime.now().strftime("%H:%M")
                        st.session_state.chat_history.append(
                            {"role": "user", "content": user_input, "time": ts}
                        )
                        st.session_state.chat_history.append(
                            {
                                "role": "assistant",
                                "content": result.answer,
                                "model": result.llm_response.model,
                                "latency": result.llm_response.latency_s,
                                "chunks": len(result.retrieved_chunks),
                                "time": ts,
                                "result": result,
                            }
                        )

                        # Log query for analytics
                        st.session_state.query_log.append(
                            {
                                "question": user_input,
                                "latency_s": result.total_time_s,
                                "top_score": result.retrieval_stats.get("top_score", 0),
                                "chunks": len(result.retrieved_chunks),
                                "model": result.llm_response.model,
                                "time": ts,
                            }
                        )
                        st.session_state.total_queries += 1
                        all_lat = [q["latency_s"] for q in st.session_state.query_log]
                        st.session_state.avg_latency = round(
                            sum(all_lat) / len(all_lat), 2
                        )

                        st.rerun()
                    except Exception as e:
                        st.error(f"Query failed: {e}")

    # Sources panel
    with col_sources:
        st.markdown(
            '<div class="section-header">📄 Retrieved Sources</div>',
            unsafe_allow_html=True,
        )

        last_result = None
        for msg in reversed(st.session_state.chat_history):
            if msg["role"] == "assistant" and "result" in msg:
                last_result = msg["result"]
                break

        if last_result:
            chunks = last_result.retrieved_chunks
            st.caption(f"Found {len(chunks)} relevant passages")

            for r in chunks:
                score_color = (
                    "#28a745"
                    if r.score > 0.6
                    else "#ffc107" if r.score > 0.4 else "#6c757d"
                )
                st.markdown(
                    f"""
                <div class="source-card">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;">
                        <strong style="font-size:0.82rem; color:#1e3a5f;">📄 {r.source}</strong>
                        <span style="background:{score_color}; color:white; padding:1px 7px; border-radius:12px; font-size:0.72rem; font-weight:600;">{r.score:.2f}</span>
                    </div>
                    <div style="color:#555; font-size:0.8rem; line-height:1.5;">{r.text[:220]}{'…' if len(r.text) > 220 else ''}</div>
                </div>
                """,
                    unsafe_allow_html=True,
                )

            # Retrieval stats
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Retrieval Statistics**")
            stats = last_result.retrieval_stats
            s1, s2 = st.columns(2)
            s1.metric("Candidates", stats.get("candidates_retrieved", "–"))
            s2.metric("After Filter", stats.get("results_after_filter", "–"))
            s1.metric("Encode (ms)", int(stats.get("encode_time_s", 0) * 1000))
            s2.metric("Search (ms)", int(stats.get("search_time_s", 0) * 1000))
        else:
            st.markdown(
                """
            <div style='text-align:center; color:#a0aab8; padding:3rem 1rem; border:1px dashed #d0d8e8; border-radius:12px;'>
                <div style='font-size:2rem;'>📭</div>
                <div style='margin-top:0.5rem; font-size:0.88rem;'>Sources will appear here after a query</div>
            </div>
            """,
                unsafe_allow_html=True,
            )

        # Clear chat
        if st.session_state.chat_history:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🗑️ Clear Chat", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()


# ══════════════════════════════════════════════════════════════
#  TAB 2: Ingest Documents
# ══════════════════════════════════════════════════════════════

with tab_ingest:
    st.markdown(
        '<div class="section-header">📥 Document Ingestion</div>',
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([3, 2])

    with col_left:
        # Upload area
        st.markdown("#### Upload Course Documents")
        uploaded = st.file_uploader(
            "Upload PDF, DOCX, TXT, or Markdown files",
            type=["pdf", "docx", "txt", "md"],
            accept_multiple_files=True,
        )

        if uploaded:
            upload_dir = ROOT / "data" / "sample_docs"
            upload_dir.mkdir(parents=True, exist_ok=True)
            saved = []
            for uf in uploaded:
                dest = upload_dir / uf.name
                dest.write_bytes(uf.read())
                saved.append(uf.name)
            st.success(f"✅ Saved {len(saved)} file(s): {', '.join(saved)}")

        st.markdown("---")
        st.markdown("#### Sample Documents (pre-loaded)")

        # Show existing docs
        doc_dir = ROOT / "data" / "sample_docs"
        existing = (
            list(doc_dir.glob("*.md"))
            + list(doc_dir.glob("*.txt"))
            + list(doc_dir.glob("*.pdf"))
        )
        if existing:
            for f in existing:
                size_kb = f.stat().st_size // 1024
                icon = {"md": "📝", "txt": "📄", "pdf": "📕"}.get(f.suffix[1:], "📄")
                st.markdown(f"`{icon} {f.name}` — {size_kb} KB")
        else:
            st.caption("No documents found in ./data/sample_docs/")

        st.markdown("---")

        # Ingest button
        data_dir = str(ROOT / "data" / "sample_docs")
        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            ingest_btn = st.button(
                "⚡ Ingest All Documents", use_container_width=True, type="primary"
            )
        with col_btn2:
            if st.button("🔄 Reset Pipeline", use_container_width=True):
                st.session_state.pipeline = None
                st.session_state.pipeline_ready = False
                st.session_state.chat_history = []
                st.session_state.ingest_stats = {}
                st.rerun()

        if ingest_btn:
            cfg_dict = get_config_dict("Config A")
            cfg_hash = hashlib.md5(str(cfg_dict).encode()).hexdigest()[:8]

            with st.spinner(
                "🔄 Building RAG pipeline… (this may take 1-2 min on first run)"
            ):
                progress = st.progress(0, "Initializing…")
                try:
                    from src.pipeline import RAGPipeline, RAGConfig

                    cfg = RAGConfig(**cfg_dict)
                    pipeline = RAGPipeline(cfg)
                    progress.progress(20, "Loading documents…")
                    stats = pipeline.ingest(data_dir)
                    progress.progress(100, "Done!")
                    time.sleep(0.3)
                    progress.empty()

                    st.session_state.pipeline = pipeline
                    st.session_state.pipeline_ready = True
                    st.session_state.ingest_stats = stats

                    if "error" not in stats:
                        st.success(
                            f"✅ Pipeline ready! {stats.get('documents',0)} documents, {stats.get('chunks',0)} chunks indexed."
                        )
                    else:
                        st.error(f"Ingestion error: {stats['error']}")
                except ImportError as e:
                    st.error(
                        f"Missing dependency: {e}\nRun: pip install -r requirements.txt"
                    )
                except Exception as e:
                    st.error(f"Ingestion failed: {e}")
                    logger.exception("Ingestion error")

    with col_right:
        st.markdown("#### Current Configuration")
        cfg_dict = get_config_dict("Preview")

        config_display = {
            "Chunk Strategy": cfg_dict["chunk_strategy"].title(),
            "Chunk Size": f"{cfg_dict['chunk_size']} chars",
            "Chunk Overlap": f"{cfg_dict['chunk_overlap']} chars",
            "Embedding Model": cfg_dict["embedding_key"].upper(),
            "Vector Database": cfg_dict["vectordb_backend"].title(),
            "LLM Provider": cfg_dict["llm_provider"].upper(),
            "LLM Model": cfg_dict["llm_model"],
            "Top-K": cfg_dict["top_k"],
            "Temperature": cfg_dict["temperature"],
        }

        for k, v in config_display.items():
            c1, c2 = st.columns([2, 2])
            c1.caption(k)
            c2.markdown(f"**{v}**")

        if st.session_state.pipeline_ready:
            stats = st.session_state.ingest_stats
            st.markdown("---")
            st.markdown("#### Ingestion Results")
            m1, m2 = st.columns(2)
            m1.metric("📄 Documents", stats.get("documents", 0))
            m2.metric("🧩 Chunks", stats.get("chunks", 0))
            m1.metric("🔢 Embedding Dim", stats.get("embedding_dim", "–"))
            m2.metric("⏱️ Time (s)", stats.get("ingest_time_s", "–"))


# ══════════════════════════════════════════════════════════════
#  TAB 3: Experiments
# ══════════════════════════════════════════════════════════════

with tab_experiments:
    st.markdown(
        '<div class="section-header">⚗️ Configuration Comparison Experiments</div>',
        unsafe_allow_html=True,
    )
    st.info(
        "Run the same questions against different RAG configurations to compare accuracy and speed."
    )

    col_exp1, col_exp2 = st.columns(2)

    with col_exp1:
        st.markdown("#### Configuration A")
        chunk_a = st.selectbox(
            "Chunk Size A", [256, 512, 1024], index=1, key="exp_chunk_a"
        )
        strategy_a = st.selectbox(
            "Strategy A", ["sentence", "fixed", "paragraph"], key="exp_strat_a"
        )
        embed_a = st.selectbox(
            "Embedding A",
            ["minilm", "mpnet"],
            key="exp_embed_a",
            format_func=lambda x: (
                "MiniLM-L6 (384d)" if x == "minilm" else "MPNet (768d)"
            ),
        )
        vdb_a = st.radio(
            "VectorDB A", ["chroma", "faiss"], key="exp_vdb_a", horizontal=True
        )
        llm_a = st.selectbox(
            "LLM A", ["llama-3.1-8b-instant", "gemma2-9b-it"], key="exp_llm_a"
        )

    with col_exp2:
        st.markdown("#### Configuration B")
        chunk_b = st.selectbox(
            "Chunk Size B", [256, 512, 1024], index=0, key="exp_chunk_b"
        )
        strategy_b = st.selectbox(
            "Strategy B", ["sentence", "fixed", "paragraph"], index=2, key="exp_strat_b"
        )
        embed_b = st.selectbox(
            "Embedding B",
            ["minilm", "mpnet"],
            index=1,
            key="exp_embed_b",
            format_func=lambda x: (
                "MiniLM-L6 (384d)" if x == "minilm" else "MPNet (768d)"
            ),
        )
        vdb_b = st.radio(
            "VectorDB B", ["chroma", "faiss"], index=1, key="exp_vdb_b", horizontal=True
        )
        llm_b = st.selectbox(
            "LLM B", ["llama-3.1-8b-instant", "gemma2-9b-it"], index=1, key="exp_llm_b"
        )

    st.markdown("---")
    test_question = st.text_input(
        "Test Question",
        value="What is overfitting in machine learning and how can it be prevented?",
        key="exp_question",
    )

    if st.button("🚀 Run Experiment", use_container_width=True):
        if not st.session_state.pipeline_ready:
            st.warning("Please ingest documents first.")
        else:
            st.info(
                "Experiment comparison simulation — in production, this runs both pipelines in parallel."
            )

            # Simulate experiment results for demo
            import random

            random.seed(42)
            exp_result = {
                "question": test_question,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "config_a": {
                    "label": f"CS{chunk_a}/{strategy_a}/{embed_a}/{vdb_a}/{llm_a}",
                    "latency": round(random.uniform(0.8, 2.5), 2),
                    "top_score": round(random.uniform(0.55, 0.92), 3),
                    "chunks": random.randint(3, 7),
                    "tokens": random.randint(300, 800),
                },
                "config_b": {
                    "label": f"CS{chunk_b}/{strategy_b}/{embed_b}/{vdb_b}/{llm_b}",
                    "latency": round(random.uniform(0.8, 2.5), 2),
                    "top_score": round(random.uniform(0.55, 0.92), 3),
                    "chunks": random.randint(3, 7),
                    "tokens": random.randint(300, 800),
                },
            }
            st.session_state.experiments.append(exp_result)
            st.success("Experiment recorded!")

    # Show experiment history
    if st.session_state.experiments:
        st.markdown("#### Experiment Results")
        for exp in reversed(st.session_state.experiments[-5:]):
            with st.expander(f"📋 {exp['timestamp']} — {exp['question'][:60]}…"):
                c1, c2 = st.columns(2)
                for col, conf_key in [(c1, "config_a"), (c2, "config_b")]:
                    conf = exp[conf_key]
                    col.markdown(
                        f"**{'Config A' if conf_key == 'config_a' else 'Config B'}**"
                    )
                    col.caption(conf["label"])
                    col.metric("Latency", f"{conf['latency']}s")
                    col.metric("Top Score", conf["top_score"])
                    col.metric("Chunks", conf["chunks"])
                    col.metric("Tokens", conf["tokens"])


# ══════════════════════════════════════════════════════════════
#  TAB 4: Analytics
# ══════════════════════════════════════════════════════════════

with tab_analytics:
    st.markdown(
        '<div class="section-header">📊 System Analytics</div>', unsafe_allow_html=True
    )

    # Top metrics
    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(
        f"""<div class="metric-card"><div class="metric-icon">💬</div>
    <div class="metric-value">{st.session_state.total_queries}</div>
    <div class="metric-label">Total Queries</div></div>""",
        unsafe_allow_html=True,
    )

    m2.markdown(
        f"""<div class="metric-card"><div class="metric-icon">⚡</div>
    <div class="metric-value">{st.session_state.avg_latency}s</div>
    <div class="metric-label">Avg Latency</div></div>""",
        unsafe_allow_html=True,
    )

    docs = st.session_state.ingest_stats.get("documents", 0)
    m3.markdown(
        f"""<div class="metric-card"><div class="metric-icon">📄</div>
    <div class="metric-value">{docs}</div>
    <div class="metric-label">Documents</div></div>""",
        unsafe_allow_html=True,
    )

    chunks = st.session_state.ingest_stats.get("chunks", 0)
    m4.markdown(
        f"""<div class="metric-card"><div class="metric-icon">🧩</div>
    <div class="metric-value">{chunks}</div>
    <div class="metric-label">Chunks Indexed</div></div>""",
        unsafe_allow_html=True,
    )

    st.markdown("<br>", unsafe_allow_html=True)

    if st.session_state.query_log:
        df = pd.DataFrame(st.session_state.query_log)

        col_g1, col_g2 = st.columns(2)

        with col_g1:
            st.markdown("#### Query Latency Over Time")
            fig = go.Figure()
            fig.add_trace(
                go.Scatter(
                    y=df["latency_s"].tolist(),
                    mode="lines+markers",
                    line=dict(color="#1a8fe3", width=2),
                    marker=dict(size=7, color="#1e3a5f"),
                    name="Latency (s)",
                )
            )
            fig.update_layout(
                xaxis_title="Query #",
                yaxis_title="Latency (s)",
                height=260,
                margin=dict(l=20, r=20, t=20, b=20),
                plot_bgcolor="white",
                paper_bgcolor="white",
            )
            fig.update_xaxes(showgrid=True, gridcolor="#f0f4f8")
            fig.update_yaxes(showgrid=True, gridcolor="#f0f4f8")
            st.plotly_chart(fig, use_container_width=True)

        with col_g2:
            st.markdown("#### Retrieval Score Distribution")
            scores = df["top_score"].tolist()
            fig2 = go.Figure(
                go.Histogram(
                    x=scores,
                    nbinsx=10,
                    marker_color="#2d6a9f",
                    opacity=0.8,
                )
            )
            fig2.update_layout(
                xaxis_title="Top Similarity Score",
                yaxis_title="Count",
                height=260,
                margin=dict(l=20, r=20, t=20, b=20),
                plot_bgcolor="white",
                paper_bgcolor="white",
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("#### Recent Query Log")
        display_df = df[
            ["question", "latency_s", "top_score", "chunks", "model", "time"]
        ].copy()
        display_df.columns = [
            "Question",
            "Latency (s)",
            "Top Score",
            "Chunks",
            "Model",
            "Time",
        ]
        display_df["Question"] = display_df["Question"].str[:60] + "…"
        st.dataframe(display_df, use_container_width=True, hide_index=True)

        # Config comparison chart (if experiments exist)
        if st.session_state.experiments:
            st.markdown("#### Experiment Comparison")
            exp_data = []
            for exp in st.session_state.experiments:
                for key in ["config_a", "config_b"]:
                    conf = exp[key]
                    exp_data.append(
                        {
                            "Config": "A" if key == "config_a" else "B",
                            "Latency": conf["latency"],
                            "Top Score": conf["top_score"],
                        }
                    )
            exp_df = pd.DataFrame(exp_data)
            fig3 = px.box(
                exp_df,
                x="Config",
                y="Latency",
                color="Config",
                color_discrete_map={"A": "#1e3a5f", "B": "#1a8fe3"},
                title="Latency Distribution by Config",
            )
            fig3.update_layout(
                height=280,
                showlegend=False,
                plot_bgcolor="white",
                paper_bgcolor="white",
            )
            st.plotly_chart(fig3, use_container_width=True)
    else:
        st.markdown(
            """
        <div style='text-align:center; padding:3rem; color:#a0aab8; border:1px dashed #d0d8e8; border-radius:12px;'>
            <div style='font-size:3rem;'>📭</div>
            <div style='margin-top:0.5rem;'>Analytics will appear after you make some queries.</div>
        </div>
        """,
            unsafe_allow_html=True,
        )


# ══════════════════════════════════════════════════════════════
#  TAB 5: About
# ══════════════════════════════════════════════════════════════

with tab_about:
    st.markdown(
        '<div class="section-header">ℹ️ About UniRAG</div>', unsafe_allow_html=True
    )

    col_about1, col_about2 = st.columns([3, 2])

    with col_about1:
        st.markdown(
            """
        ### What is UniRAG?

        **UniRAG** is a Retrieval-Augmented Generation (RAG) system designed as a university course assistant.
        It answers student questions by retrieving relevant passages from course documents and using a
        large language model to generate accurate, context-grounded responses.

        ### System Architecture

        ```
        Documents (PDF/DOCX/TXT/MD)
                ↓
        [Document Loader]  →  Metadata extraction
                ↓
        [Text Chunker]     →  Fixed / Sentence / Paragraph
                ↓
        [Embedding Model]  →  HuggingFace Sentence Transformers
                ↓
        [Vector Database]  →  ChromaDB or FAISS
                ↓  (at query time)
        [Semantic Search]  →  Cosine similarity + MMR reranking
                ↓
        [LLM Generator]   →  LLaMA-3.1 / Gemma-2 / Mixtral (via Groq)
                ↓
        [Answer + Sources]
        ```

        ### Key Features
        - **Multiple chunking strategies**: fixed-size, sentence-aware, paragraph-based
        - **Multiple embedding models**: MiniLM-L6 (384d), MPNet-Base (768d), BGE-Small
        - **Dual vector databases**: ChromaDB (persistent) and FAISS (in-memory)
        - **Multiple LLMs**: LLaMA-3.1, Gemma-2, Mixtral via Groq API
        - **MMR reranking** for diverse, non-redundant results
        - **Experiment comparison** across configurations
        - **Full analytics dashboard** with latency and score tracking
        """
        )

    with col_about2:
        st.markdown(
            """
        ### Quick Start

        1. **Add API Key** in the sidebar (Groq is free)
        2. **Configure** chunking, embedding, and LLM settings
        3. **Ingest** documents in the Ingest tab
        4. **Ask questions** in the Chat tab

        ### Supported File Types
        | Type | Extension |
        |------|-----------|
        | Markdown | `.md` |
        | Plain Text | `.txt` |
        | PDF | `.pdf` |
        | Word Doc | `.docx` |

        ### Chunking Strategies
        | Strategy | Best For |
        |----------|----------|
        | Sentence | General course notes |
        | Paragraph | Structured content |
        | Fixed | Long PDFs |

        ### Configuration Tips
        - **Small chunks (256)**: precise retrieval, less context
        - **Large chunks (1024)**: more context, may dilute relevance
        - **MPNet**: better accuracy, slower than MiniLM
        - **MMR**: helps when top chunks are repetitive

        ### Credits
        Built for CS Assignment 1 — RAG for Domain-Specific QA
        """
        )

    st.markdown("---")
    st.caption(
        "UniRAG v1.0 | Python 3.10+ | Streamlit | sentence-transformers | ChromaDB | FAISS | Groq"
    )
