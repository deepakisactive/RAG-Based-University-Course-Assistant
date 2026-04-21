"""
src/ingestion/document_loader.py
Handles loading and preprocessing of university course documents.
Supports: PDF, DOCX, TXT, Markdown.
"""

import os
import re
import logging
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class Document:
    """Represents a loaded document with metadata."""

    content: str
    source: str
    filename: str
    doc_type: str  # pdf, docx, txt, md
    course: str = "General"
    subject: str = "Unknown"
    page: Optional[int] = None
    word_count: int = 0
    char_count: int = 0
    metadata: dict = field(default_factory=dict)
    loaded_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def __post_init__(self):
        self.word_count = len(self.content.split())
        self.char_count = len(self.content)


class DocumentLoader:
    """
    Loads university course documents from disk.
    Supports PDF, DOCX, TXT, and Markdown formats.
    """

    SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".markdown"}

    def __init__(self, data_dir: str = "./data/sample_docs"):
        self.data_dir = Path(data_dir)
        self.loaded_docs: List[Document] = []
        logger.info(f"DocumentLoader initialized → {self.data_dir}")

    # ── Public API ────────────────────────────────────────────

    def load_all(self) -> List[Document]:
        """Recursively load all supported documents from data_dir."""
        docs = []
        if not self.data_dir.exists():
            logger.warning(f"Data directory not found: {self.data_dir}")
            return docs

        files = [
            p
            for p in self.data_dir.rglob("*")
            if p.suffix.lower() in self.SUPPORTED_EXTENSIONS
        ]
        logger.info(f"Found {len(files)} documents to load")

        for fpath in files:
            doc = self._load_file(fpath)
            if doc:
                docs.append(doc)
                logger.debug(f"  ✓ {fpath.name} ({doc.word_count} words)")

        self.loaded_docs = docs
        logger.info(f"Loaded {len(docs)} documents successfully")
        return docs

    def load_file(self, filepath: str) -> Optional[Document]:
        """Load a single file by path."""
        return self._load_file(Path(filepath))

    # ── Internals ─────────────────────────────────────────────

    def _load_file(self, fpath: Path) -> Optional[Document]:
        ext = fpath.suffix.lower()
        try:
            if ext == ".pdf":
                content = self._load_pdf(fpath)
            elif ext == ".docx":
                content = self._load_docx(fpath)
            elif ext in {".txt", ".md", ".markdown"}:
                content = self._load_text(fpath)
            else:
                return None

            if not content or not content.strip():
                logger.warning(f"Empty content: {fpath.name}")
                return None

            content = self._clean_text(content)
            course, subject = self._infer_metadata(fpath)

            return Document(
                content=content,
                source=str(fpath),
                filename=fpath.name,
                doc_type=ext.lstrip("."),
                course=course,
                subject=subject,
                metadata={"size_bytes": fpath.stat().st_size},
            )
        except Exception as e:
            logger.error(f"Failed to load {fpath.name}: {e}")
            return None

    def _load_pdf(self, fpath: Path) -> str:
        try:
            import PyPDF2

            text_parts = []
            with open(fpath, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text_parts.append(page.extract_text() or "")
            return "\n".join(text_parts)
        except ImportError:
            logger.warning("PyPDF2 not installed — skipping PDF")
            return ""

    def _load_docx(self, fpath: Path) -> str:
        try:
            from docx import Document as DocxDoc

            doc = DocxDoc(str(fpath))
            return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        except ImportError:
            logger.warning("python-docx not installed — skipping DOCX")
            return ""

    def _load_text(self, fpath: Path) -> str:
        for enc in ("utf-8", "latin-1", "cp1252"):
            try:
                return fpath.read_text(encoding=enc)
            except UnicodeDecodeError:
                continue
        return ""

    def _clean_text(self, text: str) -> str:
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"[^\x20-\x7E\n]", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def _infer_metadata(self, fpath: Path) -> tuple:
        """Guess course and subject from directory / filename."""
        parts = fpath.parts
        course = "General"
        subject = fpath.stem.replace("_", " ").replace("-", " ").title()

        # look for a parent folder that looks like a course code
        for part in parts:
            if re.match(r"[A-Z]{2,4}\d{3,4}", part):
                course = part
                break
            if any(
                kw in part.lower() for kw in ["course", "module", "lecture", "unit"]
            ):
                course = part
                break

        return course, subject

    # ── Stats ─────────────────────────────────────────────────

    def stats(self) -> dict:
        total_words = sum(d.word_count for d in self.loaded_docs)
        by_type: dict = {}
        for d in self.loaded_docs:
            by_type[d.doc_type] = by_type.get(d.doc_type, 0) + 1
        return {
            "total_documents": len(self.loaded_docs),
            "total_words": total_words,
            "by_type": by_type,
        }
