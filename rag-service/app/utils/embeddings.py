import asyncio

from sentence_transformers import SentenceTransformer

from app.utils.logger import log_info

_MODEL_NAME = "all-MiniLM-L6-v2"

# Module-level singleton — loaded once at startup, reused for every request.
# Loading is expensive (~1-2s); inference is fast (~5-20ms per text on CPU).
_model: SentenceTransformer | None = None


def _load() -> SentenceTransformer:
    """
    Load the model from local cache or download from HuggingFace on first run.
    HF_HOME env var controls the cache directory (set to a Docker volume).
    """
    global _model
    if _model is None:
        _model = SentenceTransformer(_MODEL_NAME)
    return _model


def _encode(text: str) -> list[float]:
    model = _load()
    # normalize_embeddings=True ensures unit-length vectors — required for
    # correct cosine similarity scoring in Weaviate.
    return model.encode(text, normalize_embeddings=True).tolist()


async def init() -> None:
    """
    Eagerly load the model at startup inside a thread pool.
    Ensures the first real request is not slow due to model loading.
    Called from FastAPI lifespan.
    """
    await asyncio.to_thread(_load)
    log_info(step="embedding_model_loaded", trace_id="system", data={"model": _MODEL_NAME})


async def generate_embedding(text: str) -> list[float]:
    """
    Encode text into a 384-dimensional float vector.
    Runs in a thread pool — sentence-transformers is synchronous.
    """
    return await asyncio.to_thread(_encode, text)
