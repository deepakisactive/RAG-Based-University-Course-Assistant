"""
src/pipeline.py
Main RAG pipeline orchestrator.
Wires together: ingestion → chunking → embedding → vector store → retrieval → generation.
"""

import logging
import time
from dataclasses import dataclass, field
from typing import List, Optional

from src.ingestion.document_loader import DocumentLoader, Document
from src.ingestion.chunker import TextChunker, Chunk
from src.embeddings.embedder import EmbedderFactory, EmbeddingModel
from src.vectordb.store import VectorStore, SearchResult, create_vector_store
from src.retrieval.retriever import Retriever
from src.generation.llm import LLMGenerator, LLMResponse, MockLLMGenerator

logger = logging.getLogger(__name__)


@dataclass
class RAGConfig:
    """All tunable parameters for one RAG configuration."""
    # Chunking
    chunk_size: int = 512
    chunk_overlap: int = 50
    chunk_strategy: str = "sentence"       # fixed | sentence | paragraph

    # Embeddings
    embedding_key: str = "minilm"          # minilm | mpnet | bge_small

    # Vector DB
    vectordb_backend: str = "chroma"       # chroma | faiss

    # Retrieval
    top_k: int = 5
    similarity_threshold: float = 0.2
    use_mmr: bool = False

    # LLM
    llm_provider: str = "groq"
    llm_model: str = "llama-3.1-8b-instant"
    llm_api_key: str = ""
    temperature: float = 0.1
    max_tokens: int = 1024

    # Label (for comparison experiments)
    config_label: str = "default"


@dataclass
class QueryResult:
    question: str
    answer: str
    retrieved_chunks: List[SearchResult]
    retrieval_stats: dict
    llm_response: LLMResponse
    config_label: str
    total_time_s: float


class RAGPipeline:
    """
    End-to-end RAG pipeline.

    Usage:
        cfg = RAGConfig(...)
        pipeline = RAGPipeline(cfg)
        pipeline.ingest("./data/sample_docs")
        result = pipeline.query("What is machine learning?")
        print(result.answer)
    """

    def __init__(self, config: RAGConfig):
        self.config = config
        self._docs: List[Document] = []
        self._chunks: List[Chunk] = []
        self._embedder: Optional[EmbeddingModel] = None
        self._vector_store: Optional[VectorStore] = None
        self._retriever: Optional[Retriever] = None
        self._generator: Optional[LLMGenerator] = None
        self._ready = False
        logger.info(f"RAGPipeline created | config={config.config_label}")

    # ── Build ─────────────────────────────────────────────────

    def ingest(self, data_dir: str, force_rebuild: bool = False) -> dict:
        """Full ingestion: load → chunk → embed → store."""
        t0 = time.time()

        # 1. Load documents
        logger.info("Step 1/4: Loading documents …")
        loader = DocumentLoader(data_dir)
        self._docs = loader.load_all()
        if not self._docs:
            logger.warning("No documents found!")
            return {"error": "No documents found", "docs": 0}

        # 2. Chunk
        logger.info("Step 2/4: Chunking …")
        chunker = TextChunker(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
            strategy=self.config.chunk_strategy,
        )
        self._chunks = chunker.chunk_documents(self._docs)

        # 3. Embed
        logger.info("Step 3/4: Generating embeddings …")
        self._embedder = EmbedderFactory.get(self.config.embedding_key)
        embeddings = self._embedder.encode_chunks(self._chunks, show_progress=True)

        # 4. Store
        logger.info("Step 4/4: Storing in vector database …")
        dim = self._embedder.dimension
        self._vector_store = create_vector_store(
            backend=self.config.vectordb_backend,
            dim=dim,
            persist_dir=f"./data/{self.config.vectordb_backend}_db_{self.config.config_label}",
        )
        self._vector_store.add_chunks(self._chunks, embeddings)
        if hasattr(self._vector_store, "persist"):
            self._vector_store.persist()

        # 5. Build retriever + generator
        self._retriever = Retriever(
            vector_store=self._vector_store,
            embedding_model=self._embedder,
            top_k=self.config.top_k,
            similarity_threshold=self.config.similarity_threshold,
            use_mmr=self.config.use_mmr,
        )

        self._generator = self._build_generator()
        self._ready = True

        elapsed = time.time() - t0
        stats = {
            "documents": len(self._docs),
            "chunks": len(self._chunks),
            "embedding_dim": dim,
            "vectordb": self.config.vectordb_backend,
            "ingest_time_s": round(elapsed, 2),
        }
        logger.info(f"Ingestion complete in {elapsed:.1f}s | {stats}")
        return stats

    def query(self, question: str, chat_history: Optional[list] = None) -> QueryResult:
        """Answer a question using the full RAG pipeline."""
        if not self._ready:
            raise RuntimeError("Pipeline not ready — call ingest() first.")

        t0 = time.time()
        results, ret_stats = self._retriever.retrieve(question)
        context = self._retriever.format_context(results)
        llm_resp = self._generator.generate_with_results(question, results, chat_history)
        total_time = time.time() - t0

        return QueryResult(
            question=question,
            answer=llm_resp.answer,
            retrieved_chunks=results,
            retrieval_stats=ret_stats,
            llm_response=llm_resp,
            config_label=self.config.config_label,
            total_time_s=round(total_time, 2),
        )

    # ── Helpers ───────────────────────────────────────────────

    def _build_generator(self) -> LLMGenerator:
        if not self.config.llm_api_key:
            logger.warning("No LLM API key — using MockLLMGenerator")
            return MockLLMGenerator()
        return LLMGenerator(
            provider=self.config.llm_provider,
            model=self.config.llm_model,
            api_key=self.config.llm_api_key,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )

    @property
    def is_ready(self) -> bool:
        return self._ready

    def doc_count(self) -> int:
        return len(self._docs)

    def chunk_count(self) -> int:
        return len(self._chunks)
