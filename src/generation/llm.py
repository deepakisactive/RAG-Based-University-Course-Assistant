"""
src/generation/llm.py
LLM-based answer generation with engineered prompts.
Supports Groq (LLaMA-3.1, Gemma-2, Mixtral) and OpenAI.
"""

import logging
import time
from dataclasses import dataclass
from typing import List, Optional

from src.vectordb.store import SearchResult

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are UniRAG, an expert University Course Assistant.

Your role is to answer student questions accurately and helpfully using ONLY the provided course materials context. 

Guidelines:
- Answer based strictly on the provided context
- If the context doesn't contain enough information, say so clearly
- Use clear, educational language suitable for university students  
- Structure longer answers with bullet points or numbered lists
- Cite the source document when referencing specific information
- If asked about topics not in the context, acknowledge the limitation
- Be concise but thorough — prioritize accuracy over length
"""

RAG_PROMPT_TEMPLATE = """COURSE MATERIALS CONTEXT:
{context}

---

STUDENT QUESTION: {question}

INSTRUCTIONS: Answer the student's question based on the context above. If the context is insufficient, say so and suggest where the student might find more information. Always be helpful and educational.

ANSWER:"""


@dataclass
class LLMResponse:
    answer: str
    model: str
    provider: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_s: float
    context_chunks: int


class LLMGenerator:
    """
    Generates answers using a configured LLM.
    Handles prompt construction, API calls, and response parsing.
    """

    def __init__(
        self,
        provider: str = "groq",
        model: str = "llama-3.1-8b-instant",
        api_key: str = "",
        temperature: float = 0.1,
        max_tokens: int = 1024,
    ):
        self.provider = provider
        self.model = model
        self.api_key = api_key
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = None
        logger.info(f"LLMGenerator | provider={provider} model={model}")

    # ── Client init (lazy) ────────────────────────────────────

    def _get_client(self):
        if self._client:
            return self._client

        if self.provider == "groq":
            try:
                from groq import Groq
                self._client = Groq(api_key=self.api_key)
            except ImportError:
                raise RuntimeError("groq not installed. Run: pip install groq")

        elif self.provider == "openai":
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise RuntimeError("openai not installed. Run: pip install openai")

        else:
            raise ValueError(f"Unknown provider: '{self.provider}'")

        return self._client

    # ── Public API ────────────────────────────────────────────

    def generate(
        self,
        question: str,
        context: str,
        chat_history: Optional[List[dict]] = None,
    ) -> LLMResponse:
        """Generate an answer given a question and retrieved context."""
        prompt = RAG_PROMPT_TEMPLATE.format(context=context, question=question)
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]

        # inject recent chat history for follow-up questions
        if chat_history:
            for turn in chat_history[-4:]:  # last 2 exchanges
                messages.append(turn)

        messages.append({"role": "user", "content": prompt})

        t0 = time.time()
        try:
            response = self._call_api(messages)
        except Exception as e:
            logger.error(f"LLM API error: {e}")
            raise
        latency = time.time() - t0

        return LLMResponse(
            answer=response["content"],
            model=self.model,
            provider=self.provider,
            prompt_tokens=response.get("prompt_tokens", 0),
            completion_tokens=response.get("completion_tokens", 0),
            total_tokens=response.get("total_tokens", 0),
            latency_s=round(latency, 2),
            context_chunks=context.count("---") + 1,
        )

    def generate_with_results(
        self,
        question: str,
        results: List[SearchResult],
        chat_history: Optional[List[dict]] = None,
        max_context_chars: int = 3000,
    ) -> LLMResponse:
        """Convenience wrapper: build context from SearchResult list then generate."""
        context = self._build_context(results, max_context_chars)
        response = self.generate(question, context, chat_history)
        response.context_chunks = len(results)
        return response

    # ── Internal ─────────────────────────────────────────────

    def _call_api(self, messages: list) -> dict:
        client = self._get_client()

        if self.provider in ("groq", "openai"):
            resp = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            usage = resp.usage or {}
            return {
                "content": resp.choices[0].message.content,
                "prompt_tokens": getattr(usage, "prompt_tokens", 0),
                "completion_tokens": getattr(usage, "completion_tokens", 0),
                "total_tokens": getattr(usage, "total_tokens", 0),
            }
        raise ValueError(f"Unhandled provider: {self.provider}")

    def _build_context(self, results: List[SearchResult], max_chars: int) -> str:
        parts, total = [], 0
        for r in results:
            block = f"[📄 {r.source} | relevance: {r.score:.2f}]\n{r.text}"
            if total + len(block) > max_chars:
                break
            parts.append(block)
            total += len(block)
        return "\n\n---\n\n".join(parts) if parts else "No relevant context found."


class MockLLMGenerator(LLMGenerator):
    """
    Fallback generator that doesn't require an API key.
    Returns a templated answer for testing / demo purposes.
    """

    def __init__(self):
        super().__init__(provider="mock", model="mock-demo")

    def generate(self, question: str, context: str, chat_history=None) -> LLMResponse:
        # Extract first 300 chars of context as a demo "answer"
        snippet = context[:300].replace("\n", " ").strip() if context else "No context available."
        answer = (
            f"**Demo Answer (no API key configured)**\n\n"
            f"Based on the retrieved course materials:\n\n"
            f"{snippet}...\n\n"
            f"*To get real LLM-generated answers, add your GROQ_API_KEY to the .env file.*"
        )
        return LLMResponse(
            answer=answer,
            model="mock",
            provider="mock",
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
            latency_s=0.05,
            context_chunks=context.count("---") + 1,
        )
