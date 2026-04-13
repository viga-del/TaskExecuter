import chromadb
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List

_collection = None


class _SimpleEmbeddingFunction:
    """Fallback embedding — no onnxruntime or sentence-transformers needed."""
    name = "simple-embedding"

    def __call__(self, input: List[str]) -> List[List[float]]:
        embeddings = []
        for text in input:
            vec = [0.0] * 128
            for ch in text.lower():
                vec[ord(ch) % 128] += 1.0
            norm = sum(x * x for x in vec) ** 0.5 or 1.0
            embeddings.append([x / norm for x in vec])
        return embeddings


def _get_collection():
    global _collection
    if _collection is None:
        Path("memory/vector_store").mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path="memory/vector_store")
        _collection = client.get_or_create_collection(
            name="task_memory",
            embedding_function=_SimpleEmbeddingFunction(),
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def save(session_id: str, goal: str, result: dict, score: float):
    try:
        col = _get_collection()
        col.add(
            ids=[str(uuid.uuid4())],
            documents=[goal],
            metadatas=[{
                "session_id": session_id,
                "score": score,
                "result": json.dumps(result)[:1000],
                "created_at": datetime.utcnow().isoformat(),
            }],
        )
    except Exception as e:
        print(f"[vector_memory] save skipped: {e}")


def search(query: str, limit: int = 5) -> list[dict]:
    try:
        col = _get_collection()
        if col.count() == 0:
            return []
        results = col.query(query_texts=[query], n_results=min(limit, col.count()))
        output = []
        for i, doc in enumerate(results["documents"][0]):
            meta = results["metadatas"][0][i]
            output.append({
                "goal": doc,
                "score": meta.get("score", 0),
                "created_at": meta.get("created_at", ""),
                "similarity": round(1 - results["distances"][0][i], 3),
                "result": json.loads(meta.get("result", "{}")),
            })
        return output
    except Exception as e:
        print(f"[vector_memory] search skipped: {e}")
        return []


def count() -> int:
    try:
        return _get_collection().count()
    except Exception:
        return 0
