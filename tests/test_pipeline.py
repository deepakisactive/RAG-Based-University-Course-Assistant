"""
tests/test_pipeline.py
Unit tests for UniRAG core modules.
Run: pytest tests/ -v
"""

import sys
import pytest
import numpy as np
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from src.ingestion.document_loader import DocumentLoader, Document
from src.ingestion.chunker import TextChunker, Chunk
from src.vectordb.store import SearchResult


# ══════════════════════════════════════════════════════════════
#  Fixtures
# ══════════════════════════════════════════════════════════════

SAMPLE_TEXT = """
Machine learning is a branch of artificial intelligence. It enables computers to learn 
from data without being explicitly programmed. There are three main types: supervised, 
unsupervised, and reinforcement learning. Supervised learning uses labeled data.
Unsupervised learning finds hidden patterns. Reinforcement learning uses rewards.
The bias-variance tradeoff is a fundamental concept. Overfitting occurs when a model 
learns noise. Underfitting occurs when a model is too simple. Cross-validation helps 
evaluate model performance reliably.
"""


@pytest.fixture
def sample_document():
    return Document(
        content=SAMPLE_TEXT.strip(),
        source="test_doc.md",
        filename="test_doc.md",
        doc_type="md",
        course="CS401",
        subject="Machine Learning",
    )


# ══════════════════════════════════════════════════════════════
#  DocumentLoader tests
# ══════════════════════════════════════════════════════════════

class TestDocumentLoader:
    def test_load_missing_dir(self):
        loader = DocumentLoader("/nonexistent/path")
        docs = loader.load_all()
        assert docs == []

    def test_load_sample_docs(self):
        loader = DocumentLoader(str(ROOT / "data" / "sample_docs"))
        docs = loader.load_all()
        assert len(docs) > 0, "Should load at least one sample document"

    def test_document_has_content(self):
        loader = DocumentLoader(str(ROOT / "data" / "sample_docs"))
        docs = loader.load_all()
        for d in docs:
            assert len(d.content) > 10
            assert d.filename != ""
            assert d.word_count > 0

    def test_stats(self):
        loader = DocumentLoader(str(ROOT / "data" / "sample_docs"))
        loader.load_all()
        stats = loader.stats()
        assert "total_documents" in stats
        assert "total_words" in stats
        assert stats["total_documents"] >= 0


# ══════════════════════════════════════════════════════════════
#  TextChunker tests
# ══════════════════════════════════════════════════════════════

class TestTextChunker:
    def test_fixed_chunking(self, sample_document):
        chunker = TextChunker(chunk_size=200, chunk_overlap=20, strategy="fixed")
        chunks = chunker.chunk_document(sample_document)
        assert len(chunks) > 0
        for c in chunks:
            assert len(c.text) <= 220  # size + small buffer

    def test_sentence_chunking(self, sample_document):
        chunker = TextChunker(chunk_size=200, chunk_overlap=20, strategy="sentence")
        chunks = chunker.chunk_document(sample_document)
        assert len(chunks) > 0
        assert all(isinstance(c, Chunk) for c in chunks)

    def test_paragraph_chunking(self, sample_document):
        chunker = TextChunker(chunk_size=300, chunk_overlap=50, strategy="paragraph")
        chunks = chunker.chunk_document(sample_document)
        assert len(chunks) > 0

    def test_chunk_metadata(self, sample_document):
        chunker = TextChunker(chunk_size=200, strategy="sentence")
        chunks = chunker.chunk_document(sample_document)
        for i, c in enumerate(chunks):
            assert c.chunk_index == i
            assert c.doc_filename == sample_document.filename
            assert c.course == "CS401"
            assert c.char_count > 0
            assert c.word_count > 0

    def test_different_chunk_sizes(self, sample_document):
        small = TextChunker(chunk_size=256).chunk_document(sample_document)
        large = TextChunker(chunk_size=1024).chunk_document(sample_document)
        assert len(small) >= len(large), "Smaller chunks should produce more chunks"

    def test_stats(self, sample_document):
        chunker = TextChunker(chunk_size=200)
        chunks = chunker.chunk_document(sample_document)
        stats = chunker.stats(chunks)
        assert stats["total_chunks"] == len(chunks)
        assert stats["avg_chars"] > 0


# ══════════════════════════════════════════════════════════════
#  Embedding tests (requires sentence-transformers)
# ══════════════════════════════════════════════════════════════

class TestEmbedder:
    def test_embedder_registration(self):
        from src.embeddings.embedder import EmbedderFactory
        available = EmbedderFactory.available()
        assert "minilm" in available
        assert "mpnet" in available

    def test_encode_strings(self):
        pytest.importorskip("sentence_transformers")
        from src.embeddings.embedder import EmbedderFactory
        model = EmbedderFactory.get("minilm")
        texts = ["Hello world", "Machine learning is great"]
        embs = model.encode(texts)
        assert embs.shape == (2, 384)
        assert np.allclose(np.linalg.norm(embs, axis=1), 1.0, atol=1e-5)  # normalized

    def test_encode_query(self):
        pytest.importorskip("sentence_transformers")
        from src.embeddings.embedder import EmbedderFactory
        model = EmbedderFactory.get("minilm")
        emb = model.encode_query("What is overfitting?")
        assert emb.shape == (384,)


# ══════════════════════════════════════════════════════════════
#  VectorStore tests
# ══════════════════════════════════════════════════════════════

class TestFAISSStore:
    def _make_chunks(self, n=5):
        return [
            Chunk(
                text=f"Sample text chunk number {i} about machine learning topics.",
                chunk_id=f"chunk_{i:04d}",
                doc_source="test.md",
                doc_filename="test.md",
                course="CS401",
                subject="ML",
                chunk_index=i,
                total_chunks=n,
                chunk_size_label="medium",
                strategy="sentence",
            )
            for i in range(n)
        ]

    def test_add_and_search(self, tmp_path):
        pytest.importorskip("faiss")
        from src.vectordb.store import FAISSVectorStore
        store = FAISSVectorStore(index_dir=str(tmp_path), dim=8)
        chunks = self._make_chunks(5)
        embeddings = np.random.randn(5, 8).astype(np.float32)
        embeddings /= np.linalg.norm(embeddings, axis=1, keepdims=True)
        store.add_chunks(chunks, embeddings)
        assert store.count() == 5
        q = np.random.randn(8).astype(np.float32)
        q /= np.linalg.norm(q)
        results = store.search(q, top_k=3)
        assert len(results) == 3
        assert all(isinstance(r, SearchResult) for r in results)
        assert all(0.0 <= r.score <= 1.0 for r in results)

    def test_empty_search(self, tmp_path):
        pytest.importorskip("faiss")
        from src.vectordb.store import FAISSVectorStore
        store = FAISSVectorStore(index_dir=str(tmp_path), dim=8)
        q = np.random.randn(8).astype(np.float32)
        results = store.search(q, top_k=3)
        assert results == []

    def test_persist_and_load(self, tmp_path):
        pytest.importorskip("faiss")
        from src.vectordb.store import FAISSVectorStore
        store = FAISSVectorStore(index_dir=str(tmp_path), dim=8)
        chunks = self._make_chunks(3)
        embs = np.eye(3, 8).astype(np.float32)
        store.add_chunks(chunks, embs)
        store.persist()

        store2 = FAISSVectorStore(index_dir=str(tmp_path), dim=8)
        loaded = store2.load()
        assert loaded
        assert store2.count() == 3


# ══════════════════════════════════════════════════════════════
#  Retriever tests
# ══════════════════════════════════════════════════════════════

class TestRetriever:
    def test_retrieve_returns_results(self, tmp_path):
        pytest.importorskip("faiss")
        pytest.importorskip("sentence_transformers")
        from src.vectordb.store import FAISSVectorStore
        from src.embeddings.embedder import EmbedderFactory
        from src.retrieval.retriever import Retriever

        model = EmbedderFactory.get("minilm")
        store = FAISSVectorStore(index_dir=str(tmp_path), dim=384)

        chunks = [
            Chunk(
                text="Overfitting is when a model learns training data noise.",
                chunk_id="c1",
                doc_source="ml.md", doc_filename="ml.md",
                course="CS401", subject="ML",
                chunk_index=0, total_chunks=2,
                chunk_size_label="medium", strategy="sentence",
            ),
            Chunk(
                text="Database normalization reduces redundancy in relational schemas.",
                chunk_id="c2",
                doc_source="db.md", doc_filename="db.md",
                course="CS305", subject="DB",
                chunk_index=0, total_chunks=2,
                chunk_size_label="medium", strategy="sentence",
            ),
        ]
        embs = model.encode_chunks(chunks)
        store.add_chunks(chunks, embs)

        retriever = Retriever(store, model, top_k=2, similarity_threshold=0.0)
        results, stats = retriever.retrieve("What is overfitting?")
        assert len(results) >= 1
        assert results[0].score > 0
        assert "total_time_s" in stats
