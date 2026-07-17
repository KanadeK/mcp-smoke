from __future__ import annotations

import json
from typing import Any
from urllib import error, request

from .base import McpTransport


class HttpTransport(McpTransport):
    def __init__(self, url: str, timeout_seconds: float = 10.0) -> None:
        self.url = url
        self.timeout_seconds = timeout_seconds
        self._next_id = 1

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        request_id = self._next_id
        self._next_id += 1
        payload = json.dumps(
            {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params or {}}
        ).encode("utf-8")
        req = request.Request(
            self.url,
            data=payload,
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "MCP-Protocol-Version": "2025-06-18",
            },
            method="POST",
        )
        try:
            with request.urlopen(req, timeout=self.timeout_seconds) as response:
                data = json.loads(response.read().decode("utf-8"))
        except error.URLError as exc:
            raise RuntimeError(f"HTTP transport failed: {exc}") from exc
        if data.get("id") != request_id:
            raise RuntimeError(f"Unexpected response id: {data.get('id')!r}")
        if "error" in data:
            raise RuntimeError(str(data["error"]))
        result = data.get("result", {})
        if not isinstance(result, dict):
            raise RuntimeError(f"Expected object result for {method}")
        return result


class SseTransport(HttpTransport):
    """Compatibility adapter for MCP servers exposing an HTTP message endpoint.

    Many SSE deployments pair an event stream with a POST message endpoint. The
    first release exercises that POST endpoint and labels it separately so teams
    can keep transport coverage visible in reports.
    """
