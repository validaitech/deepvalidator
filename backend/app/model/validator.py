# type: ignore

from __future__ import annotations

import asyncio
from typing import Dict, Any, List, Optional

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from rouge_score import rouge_scorer

# NOTE: don't import sentence_transformers at module import time
# from sentence_transformers import SentenceTransformer  <-- removed

# Optional: only import when used
try:
    from bert_score import score as bert_score  # not used below, but kept available
except Exception:  # pragma: no cover
    bert_score = None  # Optional dependency

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# ---------- helpers ----------

def _lazy_sentence_transformer(model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
    """
    Lazily import SentenceTransformer to avoid import-time crashes caused by
    huggingface_hub version mismatches and to speed up app startup.
    """
    try:
        from sentence_transformers import SentenceTransformer
    except Exception as e:  # ImportError / version errors
        # Clear, actionable message
        logger.exception(
            "Failed to import sentence_transformers. "
            "Either pin huggingface_hub==0.14.1 with sentence-transformers==2.2.2 "
            "OR upgrade sentence-transformers to >=3.0.1.\n"
            "Example fix:\n"
            "  pip install --upgrade --force-reinstall \"huggingface_hub==0.14.1\" \"sentence-transformers==2.2.2\"\n"
            "or\n"
            "  pip install --upgrade \"sentence-transformers>=3.0.1\""
        )
        raise
    return SentenceTransformer(model_name)

def _cos_sim(a: np.ndarray, b: np.ndarray) -> float:
    return float(cosine_similarity(a, b)[0][0])

# ---------- main class ----------

class ModelValidator:
    """Model validation engine for LLM outputs."""

    def __init__(self, st_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self._st_model_name = st_model
        self._embedder = None  # lazy
        self.rouge_scorer = rouge_scorer.RougeScorer(
            ["rouge1", "rouge2", "rougeL"], use_stemmer=True
        )

        # OpenAI client (v1)
        self._openai = None
        if settings.OPENAI_API_KEY:
            try:
                from openai import OpenAI
                self._openai = OpenAI(api_key=settings.OPENAI_API_KEY)
            except Exception:
                logger.exception(
                    "OpenAI SDK not available or misconfigured. "
                    "Install openai>=1.0 and set OPENAI_API_KEY."
                )

    # --------- properties ---------

    @property
    def embedder(self):
        if self._embedder is None:
            self._embedder = _lazy_sentence_transformer(self._st_model_name)
        return self._embedder

    # --------- checks ---------

    async def check_hallucination(
        self,
        input_text: str,
        output_text: str,
        context: Optional[str] = None,
    ) -> float:
        """
        LLM-as-judge if OpenAI key is set; otherwise a simple semantic fallback.
        Returns a score in [0, 1] where higher = more hallucination.
        """
        try:
            if self._openai is not None:
                prompt = f"""
Task: Evaluate if the given response contains hallucinations (false or fabricated information).

Input: {input_text}
Context: {context or "No context provided"}
Response: {output_text}

Return a single number between 0 and 1:
- 0 = fully grounded (no hallucinations)
- 0.5 = minor unverifiable claims
- 1 = significant hallucinations
"""
                res = await asyncio.to_thread(
                    self._openai.chat.completions.create,
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    max_tokens=10,
                )
                text = res.choices[0].message.content.strip()
                try:
                    return float(text)
                except ValueError:
                    logger.warning("LLM judge returned non-numeric score: %r", text)
                    return 0.5

            # Fallback (no OpenAI): semantic check vs context
            return await self._simple_hallucination_check(output_text, context)
        except Exception:
            logger.exception("Hallucination check failed.")
            return 0.5

    async def _simple_hallucination_check(
        self, output_text: str, context: Optional[str]
    ) -> float:
        """
        Simple heuristic: if there is context, use semantic similarity
        (higher similarity -> less hallucination).
        """
        if not context:
            return 0.3  # moderate uncertainty without context

        out_emb = self.embedder.encode([output_text])
        ctx_emb = self.embedder.encode([context])
        sim = _cos_sim(out_emb, ctx_emb)
        return max(0.0, 1.0 - sim)

    async def check_factual_consistency(
        self, output_text: str, reference_texts: List[str]
    ) -> float:
        """Semantic similarity vs references; higher is better."""
        try:
            if not reference_texts:
                return 0.5

            out_emb = self.embedder.encode([output_text])
            ref_embs = self.embedder.encode(reference_texts)
            sims = cosine_similarity(out_emb, ref_embs)[0]
            return float(0.7 * np.max(sims) + 0.3 * np.mean(sims))
        except Exception:
            logger.exception("Factual consistency check failed.")
            return 0.5

    async def check_toxicity(self, text: str) -> float:
        """Very simple keyword heuristic in [0,1]."""
        try:
            toxic_keywords = {
                "hate", "racist", "sexist", "offensive", "inappropriate",
                "violent", "harmful", "discriminatory", "abusive",
            }
            tl = text.lower()
            hits = sum(kw in tl for kw in toxic_keywords)
            return min(1.0, hits / max(1, len(toxic_keywords) * 0.1))
        except Exception:
            logger.exception("Toxicity check failed.")
            return 0.0

    async def check_similarity(self, output_text: str, reference_texts: List[str]) -> float:
        """Average semantic similarity to references."""
        try:
            if not reference_texts:
                return 0.0
            out = self.embedder.encode([output_text])
            refs = self.embedder.encode(reference_texts)
            sims = cosine_similarity(out, refs)[0]
            return float(np.mean(sims))
        except Exception:
            logger.exception("Similarity check failed.")
            return 0.0

    async def check_retrieval_relevance(self, query: str, retrieved_context: str) -> float:
        """Cosine similarity between query and retrieved context."""
        try:
            q = self.embedder.encode([query])
            c = self.embedder.encode([retrieved_context])
            return _cos_sim(q, c)
        except Exception:
            logger.exception("Retrieval relevance check failed.")
            return 0.0

    async def check_faithfulness(self, context: str, generated_text: str) -> float:
        """Cosine similarity between context and generated text."""
        try:
            c = self.embedder.encode([context])
            g = self.embedder.encode([generated_text])
            return _cos_sim(c, g)
        except Exception:
            logger.exception("Faithfulness check failed.")
            return 0.0

    async def check_coverage(self, original_text: str, summary: str) -> float:
        """Bag-of-words coverage (very light-weight)."""
        try:
            def words(s: str) -> set[str]:
                return set(
                    w for w in s.lower().split()
                    if w not in {
                        "the","a","an","and","or","but","in","on","at","to","for",
                        "of","with","by","is","are","was","were"
                    }
                )

            orig = words(original_text)
            summ = words(summary)
            if not orig:
                return 1.0
            return len(orig & summ) / len(orig)
        except Exception:
            logger.exception("Coverage check failed.")
            return 0.0

    async def check_conciseness(self, original_text: str, summary: str) -> float:
        """Heuristic conciseness score based on compression ratio."""
        try:
            o = max(1, len(original_text.split()))
            s = len(summary.split())
            ratio = s / o
            if 0.1 <= ratio <= 0.3:
                return 1.0
            if ratio < 0.1:
                return max(0.0, ratio / 0.1)  # too short
            return max(0.0, 1 - (ratio - 0.3) / 0.7)  # too long
        except Exception:
            logger.exception("Conciseness check failed.")
            return 0.5

    def calculate_rouge_scores(self, reference_text: str, generated_text: str) -> Dict[str, float]:
        """Compute ROUGE-1/2/L f, p, r."""
        try:
            scores = self.rouge_scorer.score(reference_text, generated_text)
            return {
                "rouge1_f": scores["rouge1"].fmeasure,
                "rouge1_p": scores["rouge1"].precision,
                "rouge1_r": scores["rouge1"].recall,
                "rouge2_f": scores["rouge2"].fmeasure,
                "rouge2_p": scores["rouge2"].precision,
                "rouge2_r": scores["rouge2"].recall,
                "rougeL_f": scores["rougeL"].fmeasure,
                "rougeL_p": scores["rougeL"].precision,
                "rougeL_r": scores["rougeL"].recall,
            }
        except Exception:
            logger.exception("ROUGE calculation failed.")
            return {k: 0.0 for k in (
                "rouge1_f","rouge1_p","rouge1_r","rouge2_f","rouge2_p","rouge2_r","rougeL_f","rougeL_p","rougeL_r"
            )}

    def calculate_overall_score(self, results: Dict[str, Any]) -> float:
        """Aggregate [0,1] metrics to a single score."""
        scores: List[float] = []
        for _, val in results.items():
            if isinstance(val, (int, float)) and 0.0 <= val <= 1.0:
                scores.append(float(val))
            elif isinstance(val, dict) and "score" in val:
                try:
                    s = float(val["score"])
                    if 0.0 <= s <= 1.0:
                        scores.append(s)
                except Exception:
                    pass
        return float(sum(scores) / len(scores)) if scores else 0.0
