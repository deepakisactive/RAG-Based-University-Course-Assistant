"""
src/embeddings/embedder.py
Embedding generation using sentence-transformers (HuggingFace).
Supports multiple models and dimensions for comparison.
"""

import logging
import time
import numpy as np
from typing import List, Optional
from src.ingestion.chunker import Chunk

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """
    Wraps a HuggingFace sentence-transformer model.
    Provides encode() for both chunks and raw strings.
    """

    def __init__(self, model_name: str, dimension: int, label: str = ""):
        self.model_name = model_name
        self.dimension = dimension
        self.label = label or model_name
        self._model = None
        logger.info(f"EmbeddingModel registered: {label} ({model_name})")

    def _load(self):
        if self._model is None:
            logger.info(f"Loading embedding model: {self.model_name} …")
            try:
                from sentence_transformers import SentenceTransformer

                self._model = SentenceTransformer(self.model_name)
                logger.info(f"  ✓ Model loaded: {self.model_name}")
            except ImportError:
                raise RuntimeError(
                    "sentence-transformers not installed. "
                    "Run: pip install sentence-transformers"
                )

    def encode(
        self, texts: List[str], batch_size: int = 32, show_progress: bool = False
    ) -> np.ndarray:
        self._load()
        t0 = time.time()
        embeddings = self._model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        elapsed = time.time() - t0
        logger.debug(f"Encoded {len(texts)} texts in {elapsed:.2f}s")
        return embeddings

    def encode_chunks(self, chunks: List[Chunk], **kwargs) -> np.ndarray:
        texts = [c.text for c in chunks]
        return self.encode(texts, **kwargs)

    def encode_query(self, query: str) -> np.ndarray:
        return self.encode([query])[0]


class EmbedderFactory:
    """Registry and factory for embedding models."""

    _registry: dict = {}

    @classmethod
    def register(cls, key: str, model_name: str, dimension: int, label: str = ""):
        cls._registry[key] = EmbeddingModel(model_name, dimension, label)

    @classmethod
    def get(cls, key: str) -> EmbeddingModel:
        if key not in cls._registry:
            raise KeyError(
                f"Embedding model '{key}' not registered. Available: {list(cls._registry)}"
            )
        return cls._registry[key]

    @classmethod
    def available(cls) -> dict:
        return {k: v.label for k, v in cls._registry.items()}


# ── Pre-register default models ──────────────────────────────
EmbedderFactory.register(
    "minilm",
    "sentence-transformers/all-MiniLM-L6-v2",
    384,
    "MiniLM-L6 (384d, fast)",
)
EmbedderFactory.register(
    "mpnet",
    "sentence-transformers/all-mpnet-base-v2",
    768,
    "MPNet-Base (768d, accurate)",
)
EmbedderFactory.register(
    "bge_small",
    "BAAI/bge-small-en-v1.5",
    384,
    "BGE-Small (384d)",
)
