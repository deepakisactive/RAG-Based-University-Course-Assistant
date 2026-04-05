"""
demo.py
Quick demo: ingest sample docs and run test queries.
Works without any API key (uses MockLLMGenerator).
Usage: python demo.py
"""

import sys
import logging
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")

from src.pipeline import RAGPipeline, RAGConfig
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()

BANNER = """
╔══════════════════════════════════════════════╗
║   🎓  UniRAG — University Course Assistant   ║
║        RAG Demo (no API key required)        ║
╚══════════════════════════════════════════════╝
"""

TEST_QUESTIONS = [
    "What is overfitting in machine learning?",
    "Explain the ACID properties of database transactions.",
    "What are the SOLID principles?",
    "What is the late submission penalty policy?",
    "What is quicksort time complexity?",
]


def main():
    console.print(BANNER, style="bold blue")

    # Build pipeline
    cfg = RAGConfig(
        chunk_size=512,
        chunk_overlap=50,
        chunk_strategy="sentence",
        embedding_key="minilm",
        vectordb_backend="chroma",
        top_k=4,
        similarity_threshold=0.2,
        llm_provider="groq",
        llm_model="llama-3.1-8b-instant",
        llm_api_key="",          # empty → uses MockLLMGenerator
        config_label="demo",
    )

    pipeline = RAGPipeline(cfg)
    data_dir = str(ROOT / "data" / "sample_docs")

    console.print("\n[bold cyan]Step 1: Ingesting documents…[/bold cyan]")
    stats = pipeline.ingest(data_dir)

    # Ingest stats table
    t = Table(title="Ingestion Results", box=box.ROUNDED)
    t.add_column("Metric", style="cyan")
    t.add_column("Value", style="bold white")
    for k, v in stats.items():
        t.add_row(str(k), str(v))
    console.print(t)

    # Query loop
    console.print("\n[bold cyan]Step 2: Running test queries…[/bold cyan]\n")
    for i, q in enumerate(TEST_QUESTIONS, 1):
        console.print(f"[bold yellow]Q{i}: {q}[/bold yellow]")
        result = pipeline.query(q)

        # Sources
        src_str = " | ".join(
            f"{r.source[:30]} ({r.score:.2f})" for r in result.retrieved_chunks[:3]
        )
        console.print(f"  [dim]Sources: {src_str}[/dim]")

        # Answer preview
        console.print(
            Panel(
                result.answer[:400] + ("…" if len(result.answer) > 400 else ""),
                title=f"Answer (top_score={result.retrieval_stats.get('top_score',0):.2f}, {result.total_time_s}s)",
                border_style="green",
                padding=(0, 1),
            )
        )
        console.print()

    console.print("[bold green]✅ Demo complete![/bold green]")
    console.print("To get real LLM answers: add GROQ_API_KEY to .env and run [cyan]streamlit run app.py[/cyan]")


if __name__ == "__main__":
    main()
