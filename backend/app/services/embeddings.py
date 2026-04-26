"""Lightweight embedding + similarity service.

We deliberately avoid requiring large model downloads for the hackathon
demo. The implementation is a deterministic hashed bag-of-tokens with
character n-grams — comparable in spirit to a tiny TF-IDF / SimHash
approach. It is good enough to:

  * detect semantic overlap between resume bullets and JD requirements,
  * surface the best evidence snippets for a skill,
  * rank adjacent skills.

The class exposes the same interface a sentence-transformer would, so
swapping it for ``sentence-transformers`` later is a one-line change.
"""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np

_TOKEN_RE = re.compile(r"[A-Za-z0-9_+#]+")
_DEFAULT_DIM = 384


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in _TOKEN_RE.findall(text or "")]


def _char_ngrams(token: str, n: int = 3) -> Iterable[str]:
    if len(token) <= n:
        yield token
        return
    for i in range(len(token) - n + 1):
        yield token[i : i + n]


def _hash_index(value: str, dim: int) -> int:
    digest = hashlib.blake2b(value.encode("utf-8"), digest_size=8).digest()
    return int.from_bytes(digest, "big") % dim


@dataclass
class EmbeddedDoc:
    text: str
    vector: np.ndarray
    metadata: dict | None = None


class EmbeddingService:
    """Deterministic, dependency-free embedding service.

    Each token contributes to a fixed-dimensional vector by hashing the
    token itself plus its character 3-grams (helps with typos / rare
    skill names). The resulting vector is L2-normalised so cosine
    similarity reduces to a dot product.
    """

    def __init__(self, dim: int = _DEFAULT_DIM) -> None:
        self.dim = dim

    def embed(self, text: str) -> np.ndarray:
        vector = np.zeros(self.dim, dtype=np.float32)
        tokens = _tokenize(text)
        if not tokens:
            return vector

        # Token frequency for a tiny TF weight.
        freq: dict[str, int] = {}
        for token in tokens:
            freq[token] = freq.get(token, 0) + 1

        for token, count in freq.items():
            tf = 1.0 + math.log(count)
            vector[_hash_index(token, self.dim)] += tf
            for gram in _char_ngrams(token):
                vector[_hash_index(f"_g_{gram}", self.dim)] += 0.4 * tf

        norm = float(np.linalg.norm(vector))
        if norm > 0:
            vector /= norm
        return vector

    def embed_many(self, texts: Sequence[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, self.dim), dtype=np.float32)
        return np.stack([self.embed(t) for t in texts])

    @staticmethod
    def cosine(a: np.ndarray, b: np.ndarray) -> float:
        if a.size == 0 or b.size == 0:
            return 0.0
        return float(np.dot(a, b))

    def best_match(
        self,
        query: str,
        candidates: Sequence[str],
        top_k: int = 3,
    ) -> list[tuple[int, float]]:
        """Return ``(index, score)`` pairs for the top matches."""
        if not candidates:
            return []
        query_vec = self.embed(query)
        cand_matrix = self.embed_many(candidates)
        scores = cand_matrix @ query_vec
        order = np.argsort(-scores)[:top_k]
        return [(int(i), float(scores[i])) for i in order]


_singleton: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    global _singleton
    if _singleton is None:
        _singleton = EmbeddingService()
    return _singleton
