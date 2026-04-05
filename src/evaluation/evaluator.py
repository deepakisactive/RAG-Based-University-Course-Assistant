"""
src/evaluation/evaluator.py
Quantitative evaluation of RAG pipeline configurations.
Measures: retrieval quality, latency, token usage, answer faithfulness.
"""

import time
import logging
import statistics
from dataclasses import dataclass, field
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


@dataclass
class EvalQuestion:
    question: str
    expected_keywords: List[str] = field(default_factory=list)
    expected_source: Optional[str] = None
    category: str = "general"


@dataclass
class EvalResult:
    question: str
    answer: str
    top_score: float
    latency_s: float
    chunks_retrieved: int
    keyword_hit_rate: float
    tokens_used: int
    config_label: str


@dataclass
class EvalReport:
    config_label: str
    results: List[EvalResult]
    avg_latency: float
    avg_top_score: float
    avg_keyword_hit_rate: float
    avg_tokens: float
    total_questions: int

    def summary(self) -> dict:
        return {
            "config": self.config_label,
            "questions": self.total_questions,
            "avg_latency_s": round(self.avg_latency, 3),
            "avg_top_score": round(self.avg_top_score, 3),
            "avg_keyword_hit_rate": round(self.avg_keyword_hit_rate, 3),
            "avg_tokens": round(self.avg_tokens, 1),
        }


# ── Standard test questions for the university domain ─────────
UNIVERSITY_TEST_QUESTIONS = [
    EvalQuestion(
        "What is overfitting in machine learning?",
        expected_keywords=["overfitting", "training", "noise", "generalize"],
        expected_source="CS401",
        category="ML",
    ),
    EvalQuestion(
        "What are the ACID properties of database transactions?",
        expected_keywords=["atomicity", "consistency", "isolation", "durability"],
        expected_source="CS305",
        category="Database",
    ),
    EvalQuestion(
        "What is the time complexity of quicksort?",
        expected_keywords=["quicksort", "O(n log n)", "pivot", "worst"],
        expected_source="CS202",
        category="Algorithms",
    ),
    EvalQuestion(
        "What does the SOLID acronym stand for?",
        expected_keywords=["single", "open", "liskov", "interface", "dependency"],
        expected_source="CS402",
        category="Software Engineering",
    ),
    EvalQuestion(
        "What is the late submission penalty policy?",
        expected_keywords=["late", "penalty", "deadline", "percent"],
        expected_source="University_Academic",
        category="Policy",
    ),
    EvalQuestion(
        "Explain the difference between supervised and unsupervised learning.",
        expected_keywords=["supervised", "unsupervised", "labeled", "patterns"],
        expected_source="CS401",
        category="ML",
    ),
    EvalQuestion(
        "What is a binary search tree and what are its operations?",
        expected_keywords=["binary", "search", "insert", "delete", "O(log n)"],
        expected_source="CS202",
        category="Data Structures",
    ),
    EvalQuestion(
        "What is SQL normalization and what are the normal forms?",
        expected_keywords=["normalization", "1NF", "2NF", "3NF", "redundancy"],
        expected_source="CS305",
        category="Database",
    ),
]


class RAGEvaluator:
    """Runs standardized evaluation over a RAGPipeline."""

    def __init__(self, pipeline, questions: Optional[List[EvalQuestion]] = None):
        self.pipeline = pipeline
        self.questions = questions or UNIVERSITY_TEST_QUESTIONS

    def run(self) -> EvalReport:
        results = []
        for q in self.questions:
            result = self._evaluate_one(q)
            results.append(result)
            logger.info(f"  [{q.category}] score={result.top_score:.2f} latency={result.latency_s:.2f}s kw={result.keyword_hit_rate:.0%}")

        return EvalReport(
            config_label=self.pipeline.config.config_label,
            results=results,
            avg_latency=statistics.mean(r.latency_s for r in results),
            avg_top_score=statistics.mean(r.top_score for r in results),
            avg_keyword_hit_rate=statistics.mean(r.keyword_hit_rate for r in results),
            avg_tokens=statistics.mean(r.tokens_used for r in results),
            total_questions=len(results),
        )

    def _evaluate_one(self, q: EvalQuestion) -> EvalResult:
        t0 = time.time()
        query_result = self.pipeline.query(q.question)
        latency = time.time() - t0

        answer_lower = query_result.answer.lower()
        hits = sum(1 for kw in q.expected_keywords if kw.lower() in answer_lower)
        kw_rate = hits / len(q.expected_keywords) if q.expected_keywords else 1.0

        top_score = query_result.retrieval_stats.get("top_score", 0.0)
        tokens = query_result.llm_response.total_tokens

        return EvalResult(
            question=q.question,
            answer=query_result.answer[:200],
            top_score=top_score,
            latency_s=round(latency, 2),
            chunks_retrieved=len(query_result.retrieved_chunks),
            keyword_hit_rate=round(kw_rate, 3),
            tokens_used=tokens,
            config_label=self.pipeline.config.config_label,
        )
