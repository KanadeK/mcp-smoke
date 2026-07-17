from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class McpTransport(ABC):
    @abstractmethod
    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        raise NotImplementedError

    def close(self) -> None:
        return None

    def __enter__(self) -> McpTransport:
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()
