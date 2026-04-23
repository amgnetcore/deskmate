"""
Pluggable embedding service using Protocol pattern.
Concrete implementation uses sentence-transformers (same model as rag-service).
"""
import asyncio
from typing import Protocol, runtime_checkable

from sentence_transformers import SentenceTransformer

from app.core.config import config
from app.utils.logger import log_info

_model: SentenceTransformer | None = None


@runtime_checkable
class EmbeddingService(Protocol):
    async def embed(self, text: str) -> list[float]:
        ...

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        ...


class SentenceTransformerEmbedding:
    """
    Wraps sentence-transformers in the EmbeddingService protocol.
    Model is loaded once at startup; encoding runs in a thread pool.
    """

    def __init__(self, model_name: str) -> None:
        self._model_name = model_name
        self._model: SentenceTransformer | None = None

    def _load(self) -> None:
        self._model = SentenceTransformer(self._model_name)
        log_info(
            step="embedding_model_loaded",
            trace_id="system",
            data={"model": self._model_name},
        )

    def _encode(self, text: str) -> list[float]:
        assert self._model is not None
        return self._model.encode(text, normalize_embeddings=True).tolist()

    def _encode_batch(self, texts: list[str]) -> list[list[float]]:
        assert self._model is not None
        return self._model.encode(texts, normalize_embeddings=True).tolist()

    async def embed(self, text: str) -> list[float]:
        return await asyncio.to_thread(self._encode, text)

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return await asyncio.to_thread(self._encode_batch, texts)


# Module-level singleton — initialised once at startup
_embedding_service: SentenceTransformerEmbedding | None = None


async def init_embedding_service() -> None:
    global _embedding_service
    _embedding_service = SentenceTransformerEmbedding(config.EMBEDDING_MODEL)
    await asyncio.to_thread(_embedding_service._load)


def get_embedding_service() -> SentenceTransformerEmbedding:
    if _embedding_service is None:
        raise RuntimeError("Embedding service not initialised — was init_embedding_service() called?")
    return _embedding_service
