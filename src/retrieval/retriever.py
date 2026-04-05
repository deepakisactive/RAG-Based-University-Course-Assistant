"""
src/retrieval/retriever.py
Semantic search + ranking pipeline.
Supports score thresholding, MMR-style diversity, and result formatting.
"""

import logging
import time
import numpy as np
from typing import List, Optional, Tuple

from src.vectordb.store import VectorStore, SearchResult
from src.embeddings.embedder import EmbeddingModel

logger = logging.getLogger(__name__)


class Retriever:
    """
    Semantic retriever over a VectorStore.
    Steps:
      1. Encode query with the configured embedding model
      2. Search vector store for top_k candidates
      3. Filter by similarity threshold
      4. Optionally apply MMR for diversity
      5. Return ranked SearchResult list
    """

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_model: EmbeddingModel,
        top_k: int = 5,
        similarity_threshold: float = 0.2,
        use_mmr: bool = False,
        mmr_lambda: float = 0.5,
    ):
        self.store = vector_store
        self.embedder = embedding_model
        self.top_k = top_k
        self.similarity_threshold = similarity_threshold
        self.use_mmr = use_mmr
        self.mmr_lambda = mmr_lambda

    # ── Public API ────────────────────────────────────────────

    def retrieve(self, query: str, top_k: Optional[int] = None) -> Tuple[List[SearchResult], dict]:
        """
        Retrieve relevant chunks for a query.
        Returns (results, stats_dict).
        """
        k = top_k or self.top_k
        t0 = time.time()

        # 1. Encode
        query_emb = self.embedder.encode_query(query)
        encode_time = time.time() - t0

        # 2. Search (fetch 2x to allow for filtering)
        raw_results = self.store.search(query_emb, top_k=k * 2)
        search_time = time.time() - t0 - encode_time

        # 3. Threshold filter
        filtered = [r for r in raw_results if r.score >= self.similarity_threshold]
        if not filtered and raw_results:
            # always return at least 1 result
            filtered = raw_results[:1]

        # 4. MMR diversity reranking
        if self.use_mmr and len(filtered) > k:
            filtered = self._mmr(query_emb, filtered, k)
        else:
            filtered = filtered[:k]

        # 5. Re-index ranks
        for i, r in enumerate(filtered):
            r.rank = i + 1

        total_time = time.time() - t0
        stats = {
            "query": query,
            "candidates_retrieved": len(raw_results),
            "results_after_filter": len(filtered),
            "encode_time_s": round(encode_time, 3),
            "search_time_s": round(search_time, 3),
            "total_time_s": round(total_time, 3),
            "top_score": filtered[0].score if filtered else 0.0,
        }
        logger.info(
            f"Retrieved {len(filtered)} chunks for '{query[:60]}' "
            f"(top score={stats['top_score']:.3f}, {total_time*1000:.0f}ms)"
        )
        return filtered, stats

    def format_context(self, results: List[SearchResult], max_chars: int = 3000) -> str:
        """Build a formatted context string for the LLM prompt."""
        parts = []
        total = 0
        for r in results:
            header = f"[Source: {r.source} | Score: {r.score:.2f}]"
            block = f"{header}\n{r.text}"
            if total + len(block) > max_chars:
                break
            parts.append(block)
            total += len(block)
        return "\n\n---\n\n".join(parts)

    # ── MMR ───────────────────────────────────────────────────

    def _mmr(
        self,
        query_emb: np.ndarray,
        candidates: List[SearchResult],
        k: int,
    ) -> List[SearchResult]:
        """
        Maximal Marginal Relevance reranking for diversity.
        λ=1 → pure relevance, λ=0 → pure diversity.
        """
        # re-encode candidate texts to get their embeddings
        texts = [r.text for r in candidates]
        doc_embs = self.embedder.encode(texts)
        q = query_emb / (np.linalg.norm(query_emb) + 1e-9)

        selected_indices = []
        remaining = list(range(len(candidates)))

        for _ in range(min(k, len(candidates))):
            best_idx, best_score = None, -float("inf")
            for i in remaining:
                rel = np.dot(q, doc_embs[i])
                if selected_indices:
                    sim_to_selected = max(np.dot(doc_embs[i], doc_embs[j]) for j in selected_indices)
                else:
                    sim_to_selected = 0.0
                score = self.mmr_lambda * rel - (1 - self.mmr_lambda) * sim_to_selected
                if score > best_score:
                    best_score = score
                    best_idx = i

            selected_indices.append(best_idx)
            remaining.remove(best_idx)

        return [candidates[i] for i in selected_indices]
