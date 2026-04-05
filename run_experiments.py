"""
run_experiments.py
CLI script to run comparative experiments across multiple RAG configurations.
Usage:  python run_experiments.py
Results saved to outputs/experiment_results.csv and outputs/experiment_report.txt
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime

# path setup
ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/experiments.log"),
    ],
)
logger = logging.getLogger("Experiments")


def run_experiment(cfg_dict: dict, data_dir: str) -> dict:
    from src.pipeline import RAGPipeline, RAGConfig
    cfg = RAGConfig(**cfg_dict)
    pipeline = RAGPipeline(cfg)
    stats = pipeline.ingest(data_dir)
    logger.info(f"Config '{cfg.config_label}' ingested: {stats}")
    return pipeline, stats


def compare_configs():
    """Run two canonical configurations and compare."""
    data_dir = str(ROOT / "data" / "sample_docs")
    output_dir = ROOT / "outputs"
    output_dir.mkdir(exist_ok=True)

    api_key = os.getenv("GROQ_API_KEY", "")

    # ── Config A: small chunks + MiniLM + ChromaDB + LLaMA ───
    config_a = {
        "chunk_size": 256,
        "chunk_overlap": 50,
        "chunk_strategy": "sentence",
        "embedding_key": "minilm",
        "vectordb_backend": "chroma",
        "top_k": 5,
        "similarity_threshold": 0.2,
        "use_mmr": False,
        "llm_provider": "groq",
        "llm_model": "llama-3.1-8b-instant",
        "llm_api_key": api_key,
        "temperature": 0.1,
        "max_tokens": 1024,
        "config_label": "Config-A: Small/MiniLM/Chroma/LLaMA",
    }

    # ── Config B: large chunks + MPNet + FAISS + Gemma ────────
    config_b = {
        "chunk_size": 1024,
        "chunk_overlap": 100,
        "chunk_strategy": "paragraph",
        "embedding_key": "mpnet",
        "vectordb_backend": "faiss",
        "top_k": 5,
        "similarity_threshold": 0.2,
        "use_mmr": True,
        "llm_provider": "groq",
        "llm_model": "gemma2-9b-it",
        "llm_api_key": api_key,
        "temperature": 0.1,
        "max_tokens": 1024,
        "config_label": "Config-B: Large/MPNet/FAISS/Gemma",
    }

    test_questions = [
        "What is overfitting in machine learning?",
        "Explain the ACID properties of database transactions.",
        "What is the time complexity of quicksort?",
        "What are the SOLID principles in software engineering?",
        "What is the late submission penalty for assignments?",
    ]

    results = []

    for cfg_dict in [config_a, config_b]:
        logger.info(f"\n{'='*60}")
        logger.info(f"Running: {cfg_dict['config_label']}")
        logger.info(f"{'='*60}")

        try:
            pipeline, ingest_stats = run_experiment(cfg_dict, data_dir)

            for q in test_questions:
                try:
                    result = pipeline.query(q)
                    results.append({
                        "config": cfg_dict["config_label"],
                        "question": q,
                        "latency_s": result.total_time_s,
                        "top_score": result.retrieval_stats.get("top_score", 0),
                        "chunks": len(result.retrieved_chunks),
                        "llm_latency_s": result.llm_response.latency_s,
                        "tokens": result.llm_response.total_tokens,
                        "answer_preview": result.answer[:120],
                    })
                    logger.info(f"  Q: {q[:50]}…  score={results[-1]['top_score']:.3f}  t={results[-1]['latency_s']}s")
                except Exception as e:
                    logger.error(f"  Query failed: {e}")

        except Exception as e:
            logger.error(f"Pipeline failed for {cfg_dict['config_label']}: {e}")

    # ── Save results ─────────────────────────────────────────
    if results:
        import csv
        csv_path = output_dir / "experiment_results.csv"
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        logger.info(f"\nResults saved to {csv_path}")

        # ── Text report ───────────────────────────────────────
        report_path = output_dir / "experiment_report.txt"
        _write_text_report(results, report_path)
        logger.info(f"Report saved to {report_path}")

    return results


def _write_text_report(results: list, path: Path):
    from collections import defaultdict
    import statistics

    groups = defaultdict(list)
    for r in results:
        groups[r["config"]].append(r)

    lines = [
        "=" * 70,
        "RAG EXPERIMENT REPORT — University Course Assistant",
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "=" * 70,
        "",
    ]

    for cfg_label, cfg_results in groups.items():
        lines += [
            f"CONFIGURATION: {cfg_label}",
            "-" * 50,
            f"  Questions evaluated : {len(cfg_results)}",
            f"  Avg latency (s)     : {statistics.mean(r['latency_s'] for r in cfg_results):.3f}",
            f"  Avg top score       : {statistics.mean(r['top_score'] for r in cfg_results):.3f}",
            f"  Avg tokens used     : {statistics.mean(r['tokens'] or 0 for r in cfg_results):.0f}",
            f"  Avg chunks retrieved: {statistics.mean(r['chunks'] for r in cfg_results):.1f}",
            "",
        ]
        for r in cfg_results:
            lines += [
                f"  Q: {r['question'][:65]}",
                f"     Score={r['top_score']:.3f}  Latency={r['latency_s']}s  Tokens={r['tokens']}",
                f"     Answer: {r['answer_preview']}…",
                "",
            ]

    lines += ["=" * 70, "END OF REPORT"]
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    Path("logs").mkdir(exist_ok=True)
    compare_configs()
