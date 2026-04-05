"""
src/vectordb/store.py
Vector database abstraction layer.
Implements ChromaDB and FAISS backends behind a common interface.
"""

import os
import logging
import pickle
import numpy as np
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from src.ingestion.chunker import Chunk
from src.embeddings.embedder import EmbeddingModel

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """A single retrieved chunk with its similarity score."""
    chunk: Chunk
    score: float
    rank: int

    @property
    def text(self) -> str:
        return self.chunk.text

    @property
    def source(self) -> str:
        return self.chunk.doc_filename


class VectorStore(ABC):
    """Common interface for all vector database backends."""

    @abstractmethod
    def add_chunks(self, chunks: List[Chunk], embeddings: np.ndarray) -> None: ...

    @abstractmethod
    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[SearchResult]: ...

    @abstractmethod
    def count(self) -> int: ...

    @abstractmethod
    def clear(self) -> None: ...

    @abstractmethod
    def persist(self) -> None: ...


# ── ChromaDB Implementation ───────────────────────────────────

class ChromaVectorStore(VectorStore):
    """
    ChromaDB-backed vector store.
    Supports persistent storage and metadata filtering.
    """

    def __init__(self, persist_dir: str = "./data/chroma_db", collection_name: str = "university_rag"):
        self.persist_dir = persist_dir
        self.collection_name = collection_name
        self._client = None
        self._collection = None

    def _init(self):
        if self._collection is not None:
            return
        try:
            import chromadb
            from chromadb.config import Settings
            os.makedirs(self.persist_dir, exist_ok=True)
            self._client = chromadb.PersistentClient(path=self.persist_dir)
            self._collection = self._client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"},
            )
            logger.info(f"ChromaDB ready | collection={self.collection_name} | docs={self._collection.count()}")
        except ImportError:
            raise RuntimeError("chromadb not installed. Run: pip install chromadb")

    def add_chunks(self, chunks: List[Chunk], embeddings: np.ndarray) -> None:
        self._init()
        batch_size = 500
        for i in range(0, len(chunks), batch_size):
            batch_chunks = chunks[i : i + batch_size]
            batch_embs   = embeddings[i : i + batch_size]
            self._collection.add(
                ids=[c.chunk_id for c in batch_chunks],
                embeddings=batch_embs.tolist(),
                documents=[c.text for c in batch_chunks],
                metadatas=[
                    {
                        "filename": c.doc_filename,
                        "course": c.course,
                        "subject": c.subject,
                        "chunk_index": c.chunk_index,
                        "strategy": c.strategy,
                        "chunk_size_label": c.chunk_size_label,
                        "source": c.doc_source,
                    }
                    for c in batch_chunks
                ],
            )
        logger.info(f"ChromaDB: added {len(chunks)} chunks")

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[SearchResult]:
        self._init()
        results = self._collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k, self._collection.count() or 1),
            include=["documents", "metadatas", "distances"],
        )
        search_results = []
        for rank, (doc, meta, dist) in enumerate(
            zip(results["documents"][0], results["metadatas"][0], results["distances"][0])
        ):
            score = 1.0 - dist  # cosine distance → similarity
            chunk = Chunk(
                text=doc,
                chunk_id=f"chroma_result_{rank}",
                doc_source=meta.get("source", ""),
                doc_filename=meta.get("filename", ""),
                course=meta.get("course", ""),
                subject=meta.get("subject", ""),
                chunk_index=int(meta.get("chunk_index", 0)),
                total_chunks=0,
                chunk_size_label=meta.get("chunk_size_label", ""),
                strategy=meta.get("strategy", ""),
            )
            search_results.append(SearchResult(chunk=chunk, score=round(score, 4), rank=rank + 1))
        return search_results

    def count(self) -> int:
        self._init()
        return self._collection.count()

    def clear(self) -> None:
        self._init()
        self._client.delete_collection(self.collection_name)
        self._collection = None
        self._init()

    def persist(self) -> None:
        pass  # PersistentClient auto-persists


# ── FAISS Implementation ──────────────────────────────────────

class FAISSVectorStore(VectorStore):
    """
    FAISS-backed vector store (in-memory + pickle serialization).
    Uses cosine similarity via inner product on normalized vectors.
    """

    def __init__(self, index_dir: str = "./data/faiss_index", dim: int = 384):
        self.index_dir = Path(index_dir)
        self.dim = dim
        self._index = None
        self._chunks: List[Chunk] = []
        self.index_dir.mkdir(parents=True, exist_ok=True)

    def _init(self):
        if self._index is not None:
            return
        try:
            import faiss
            self._index = faiss.IndexFlatIP(self.dim)  # inner product = cosine on L2-normed vecs
            logger.info(f"FAISS index created | dim={self.dim}")
        except ImportError:
            raise RuntimeError("faiss-cpu not installed. Run: pip install faiss-cpu")

    def add_chunks(self, chunks: List[Chunk], embeddings: np.ndarray) -> None:
        self._init()
        normed = embeddings / (np.linalg.norm(embeddings, axis=1, keepdims=True) + 1e-9)
        self._index.add(normed.astype(np.float32))
        self._chunks.extend(chunks)
        logger.info(f"FAISS: added {len(chunks)} chunks (total={len(self._chunks)})")

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[SearchResult]:
        self._init()
        if len(self._chunks) == 0:
            return []
        q = query_embedding / (np.linalg.norm(query_embedding) + 1e-9)
        q = q.reshape(1, -1).astype(np.float32)
        scores, indices = self._index.search(q, min(top_k, len(self._chunks)))
        results = []
        for rank, (score, idx) in enumerate(zip(scores[0], indices[0])):
            if idx < 0 or idx >= len(self._chunks):
                continue
            results.append(SearchResult(chunk=self._chunks[idx], score=round(float(score), 4), rank=rank + 1))
        return results

    def count(self) -> int:
        return len(self._chunks)

    def clear(self) -> None:
        import faiss
        self._index = faiss.IndexFlatIP(self.dim)
        self._chunks = []

    def persist(self) -> None:
        import faiss
        faiss.write_index(self._index, str(self.index_dir / "faiss.index"))
        with open(self.index_dir / "chunks.pkl", "wb") as f:
            pickle.dump(self._chunks, f)
        logger.info(f"FAISS index saved to {self.index_dir}")

    def load(self) -> bool:
        import faiss
        idx_path = self.index_dir / "faiss.index"
        chk_path = self.index_dir / "chunks.pkl"
        if idx_path.exists() and chk_path.exists():
            self._index = faiss.read_index(str(idx_path))
            with open(chk_path, "rb") as f:
                self._chunks = pickle.load(f)
            logger.info(f"FAISS loaded {len(self._chunks)} chunks from disk")
            return True
        return False


# ── Factory ───────────────────────────────────────────────────

def create_vector_store(backend: str = "chroma", dim: int = 384, **kwargs) -> VectorStore:
    if backend == "chroma":
        return ChromaVectorStore(**kwargs)
    elif backend == "faiss":
        return FAISSVectorStore(dim=dim, **kwargs)
    raise ValueError(f"Unknown vector store backend: '{backend}'")
