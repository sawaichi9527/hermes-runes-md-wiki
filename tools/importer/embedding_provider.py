"""Embedding backend adapter for Hermes Runes.

Current deployment uses the local llama.cpp bge-m3 endpoint:
    http://127.0.0.1:1934/v1

The adapter keeps the upstream sentence-transformers path available, but the
Runes deployment is configured for HTTP + 1024-dimensional bge-m3.
"""

from __future__ import annotations

import json
import math
import os
import urllib.error
import urllib.request
from typing import Iterable

from db_config import load_default_env_files


DEFAULT_HTTP_BASE_URL = "http://127.0.0.1:1934/v1"
DEFAULT_HTTP_MODEL = "/models/bge-m3-q8_0.gguf"
DEFAULT_HTTP_DIM = 1024

DEFAULT_ST_MODEL = "BAAI/bge-base-en-v1.5"
DEFAULT_ST_DIM = 768


def _env() -> None:
    load_default_env_files()


def backend() -> str:
    _env()
    return (os.environ.get("HERMES_EMBEDDING_BACKEND") or "sentence_transformers").strip().lower()


def model_name() -> str:
    _env()
    if backend() == "http":
        return os.environ.get("HERMES_EMBEDDING_MODEL") or DEFAULT_HTTP_MODEL
    return os.environ.get("HERMES_EMBEDDING_MODEL") or DEFAULT_ST_MODEL


def expected_dim() -> int:
    _env()
    raw = os.environ.get("HERMES_EMBEDDING_DIM")
    if raw:
        return int(raw)
    return DEFAULT_HTTP_DIM if backend() == "http" else DEFAULT_ST_DIM


def base_url() -> str:
    _env()
    return (os.environ.get("HERMES_EMBEDDING_BASE_URL") or DEFAULT_HTTP_BASE_URL).rstrip("/")


def batch_size() -> int:
    _env()
    return max(1, int(os.environ.get("HERMES_EMBEDDING_BATCH_SIZE") or "16"))


def available() -> bool:
    try:
        if backend() == "http":
            req = urllib.request.Request(base_url() + "/models", method="GET")
            with urllib.request.urlopen(req, timeout=3):
                return True
        import sentence_transformers  # noqa: F401
        return True
    except Exception:
        return False


def _normalize(values: list[float]) -> list[float]:
    norm = math.sqrt(sum(float(v) * float(v) for v in values))
    if norm <= 0:
        return [float(v) for v in values]
    return [float(v) / norm for v in values]


def _http_embed_batch(texts: list[str]) -> list[list[float]]:
    payload = json.dumps({"input": texts, "model": model_name()}).encode("utf-8")
    req = urllib.request.Request(
        base_url() + "/embeddings",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"embedding HTTP {exc.code}: {detail}") from exc
    except Exception as exc:
        raise RuntimeError(f"embedding request failed: {exc}") from exc

    items = data.get("data")
    if not isinstance(items, list) or len(items) != len(texts):
        raise RuntimeError(f"embedding response count mismatch: got={len(items) if isinstance(items, list) else 'n/a'} expected={len(texts)}")
    # llama.cpp returns data in input order; sort by index when present.
    if all(isinstance(item, dict) and "index" in item for item in items):
        items = sorted(items, key=lambda item: item["index"])

    out: list[list[float]] = []
    for item in items:
        values = item.get("embedding") if isinstance(item, dict) else None
        if not isinstance(values, list):
            raise RuntimeError("embedding response missing embedding list")
        vec = _normalize([float(v) for v in values])
        if len(vec) != expected_dim():
            raise RuntimeError(f"embedding dim mismatch: got={len(vec)} expected={expected_dim()}")
        out.append(vec)
    return out


def _st_embed_batch(texts: list[str]) -> list[list[float]]:
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name())
    vectors = model.encode(texts, normalize_embeddings=True)
    out: list[list[float]] = []
    for vec in vectors:
        values = vec.tolist() if hasattr(vec, "tolist") else list(vec)
        if len(values) != expected_dim():
            raise RuntimeError(f"embedding dim mismatch: got={len(values)} expected={expected_dim()}")
        out.append([float(v) for v in values])
    return out


def embed_texts(texts: Iterable[str]) -> list[list[float]]:
    """Embed texts with the configured backend, preserving input order."""
    items = [str(t) for t in texts]
    if not items:
        return []
    if backend() == "http":
        out: list[list[float]] = []
        for i in range(0, len(items), batch_size()):
            out.extend(_http_embed_batch(items[i : i + batch_size()]))
        return out
    return _st_embed_batch(items)


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
