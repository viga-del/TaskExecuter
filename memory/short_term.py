from collections import deque
from typing import Any


class ShortTermMemory:
    """Sliding window context memory for the current session."""

    def __init__(self, max_size: int = 20):
        self._store: deque[dict] = deque(maxlen=max_size)

    def add(self, role: str, content: Any):
        self._store.append({"role": role, "content": str(content)})

    def get_context(self) -> list[dict]:
        return list(self._store)

    def clear(self):
        self._store.clear()

    def summary(self) -> str:
        return "\n".join(f"[{m['role']}]: {m['content']}" for m in self._store)
