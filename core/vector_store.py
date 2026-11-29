from collections import OrderedDict
from dataclasses import dataclass
from hashlib import sha256
from threading import RLock

import numpy as np

from config import EMBEDDING_MODEL
from core.chunking import TextChunk
from tools.rag_tool import embed_texts

MAX_INDEX_CHUNKS = 1200
_INDEX_CACHE_SIZE = 3
_INDEX_CACHE: OrderedDict[str, np.ndarray] = OrderedDict()
_INDEX_CACHE_LOCK = RLock()


@dataclass
class VectorIndex:
    matrix: np.ndarray
    chunks: list[TextChunk]


def _cache_key(texts: list[str]) -> str:
    digest = sha256()
    digest.update(EMBEDDING_MODEL.encode("utf-8"))
    for text in texts:
        encoded = text.encode("utf-8")
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
    return digest.hexdigest()


def _create_embedding_matrix(texts: list[str]) -> np.ndarray:
    batch_size = 64
    batches = [
        embed_texts(texts[start : start + batch_size])
        for start in range(0, len(texts), batch_size)
    ]
    matrix = np.vstack(batches)
    matrix.setflags(write=False)
    return matrix


def _get_embedding_matrix(texts: list[str]) -> np.ndarray:
    key = _cache_key(texts)
    with _INDEX_CACHE_LOCK:
        cached = _INDEX_CACHE.get(key)
        if cached is not None:
            _INDEX_CACHE.move_to_end(key)
            return cached

    matrix = _create_embedding_matrix(texts)
    with _INDEX_CACHE_LOCK:
        cached = _INDEX_CACHE.get(key)
        if cached is not None:
            _INDEX_CACHE.move_to_end(key)
            return cached

        _INDEX_CACHE[key] = matrix
        while len(_INDEX_CACHE) > _INDEX_CACHE_SIZE:
            _INDEX_CACHE.popitem(last=False)
    return matrix


def build_index(chunks: list[TextChunk]) -> VectorIndex:
    if not chunks:
        raise ValueError("Cannot build a vector index without text chunks.")
    if len(chunks) > MAX_INDEX_CHUNKS:
        raise ValueError(
            f"The document creates more than {MAX_INDEX_CHUNKS} passages. "
            "Upload a smaller document or reduce its text."
        )

    texts = [chunk["text"] for chunk in chunks]
    return VectorIndex(
        matrix=_get_embedding_matrix(texts),
        chunks=chunks,
    )
