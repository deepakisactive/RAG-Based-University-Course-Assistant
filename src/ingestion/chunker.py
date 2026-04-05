"""
src/ingestion/chunker.py
Text chunking strategies for RAG document processing.
Supports: fixed-size, sentence-aware, and paragraph-based chunking.
"""

import re
import logging
from dataclasses import dataclass, field
from typing import List, Literal
from src.ingestion.document_loader import Document

logger = logging.getLogger(__name__)

ChunkStrategy = Literal["fixed", "sentence", "paragraph"]


@dataclass
class Chunk:
    """A chunk of text with positional and source metadata."""
    text: str
    chunk_id: str
    doc_source: str
    doc_filename: str
    course: str
    subject: str
    chunk_index: int
    total_chunks: int
    chunk_size_label: str    # small | medium | large
    strategy: str
    char_count: int = 0
    word_count: int = 0
    metadata: dict = field(default_factory=dict)

    def __post_init__(self):
        self.char_count = len(self.text)
        self.word_count = len(self.text.split())


class TextChunker:
    """
    Splits documents into chunks using three strategies:
      - fixed    : simple character-window slicing with overlap
      - sentence : splits on sentence boundaries
      - paragraph: splits on blank lines / paragraph breaks
    """

    SIZE_LABELS = {256: "small", 512: "medium", 1024: "large"}

    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        strategy: ChunkStrategy = "sentence",
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.strategy = strategy
        self.size_label = self.SIZE_LABELS.get(chunk_size, f"custom-{chunk_size}")
        logger.info(
            f"TextChunker | size={chunk_size} overlap={chunk_overlap} strategy={strategy}"
        )

    # ── Public API ────────────────────────────────────────────

    def chunk_documents(self, documents: List[Document]) -> List[Chunk]:
        all_chunks: List[Chunk] = []
        for doc in documents:
            chunks = self.chunk_document(doc)
            all_chunks.extend(chunks)
        logger.info(f"Total chunks produced: {len(all_chunks)}")
        return all_chunks

    def chunk_document(self, doc: Document) -> List[Chunk]:
        if self.strategy == "fixed":
            raw_chunks = self._fixed_chunks(doc.content)
        elif self.strategy == "paragraph":
            raw_chunks = self._paragraph_chunks(doc.content)
        else:  # default: sentence
            raw_chunks = self._sentence_chunks(doc.content)

        chunks = []
        for i, text in enumerate(raw_chunks):
            chunk = Chunk(
                text=text,
                chunk_id=f"{doc.filename}__chunk{i:04d}",
                doc_source=doc.source,
                doc_filename=doc.filename,
                course=doc.course,
                subject=doc.subject,
                chunk_index=i,
                total_chunks=len(raw_chunks),
                chunk_size_label=self.size_label,
                strategy=self.strategy,
                metadata={
                    "chunk_size": self.chunk_size,
                    "chunk_overlap": self.chunk_overlap,
                    **doc.metadata,
                },
            )
            chunks.append(chunk)
        return chunks

    # ── Strategies ────────────────────────────────────────────

    def _fixed_chunks(self, text: str) -> List[str]:
        """Simple sliding window over characters."""
        step = self.chunk_size - self.chunk_overlap
        chunks = []
        for start in range(0, len(text), step):
            chunk = text[start : start + self.chunk_size].strip()
            if chunk:
                chunks.append(chunk)
        return chunks

    def _sentence_chunks(self, text: str) -> List[str]:
        """Accumulate sentences until chunk_size is reached."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        chunks, current, current_len = [], [], 0

        for sent in sentences:
            sent = sent.strip()
            if not sent:
                continue
            slen = len(sent)

            if current_len + slen > self.chunk_size and current:
                chunks.append(" ".join(current))
                # carry overlap sentences back
                overlap_chars = 0
                overlap_sents = []
                for s in reversed(current):
                    if overlap_chars + len(s) <= self.chunk_overlap:
                        overlap_sents.insert(0, s)
                        overlap_chars += len(s)
                    else:
                        break
                current = overlap_sents
                current_len = overlap_chars

            current.append(sent)
            current_len += slen

        if current:
            chunks.append(" ".join(current))
        return [c for c in chunks if c.strip()]

    def _paragraph_chunks(self, text: str) -> List[str]:
        """Split on paragraph breaks, merge short ones."""
        paragraphs = re.split(r"\n{2,}", text)
        chunks, current, current_len = [], [], 0

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            plen = len(para)

            if current_len + plen > self.chunk_size and current:
                chunks.append("\n\n".join(current))
                current = []
                current_len = 0

            current.append(para)
            current_len += plen

        if current:
            chunks.append("\n\n".join(current))
        return [c for c in chunks if c.strip()]

    # ── Stats ─────────────────────────────────────────────────

    def stats(self, chunks: List[Chunk]) -> dict:
        sizes = [c.char_count for c in chunks]
        return {
            "total_chunks": len(chunks),
            "avg_chars": round(sum(sizes) / len(sizes)) if sizes else 0,
            "min_chars": min(sizes) if sizes else 0,
            "max_chars": max(sizes) if sizes else 0,
            "strategy": self.strategy,
            "chunk_size": self.chunk_size,
        }
