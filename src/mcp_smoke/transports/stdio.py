from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Mapping
from typing import Any, cast

from .base import McpTransport


class StdioTransport(McpTransport):
    def __init__(
        self,
        command: str,
        args: list[str] | None = None,
        env: Mapping[str, str] | None = None,
        timeout_seconds: float = 10.0,
    ) -> None:
        self.command = sys.executable if command == "python" else command
        self.args = args or []
        self.timeout_seconds = timeout_seconds
        process_env = os.environ.copy()
        process_env.update(env or {})
        self._next_id = 1
        self._process = subprocess.Popen(
            [self.command, *self.args],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=False,
            env=process_env,
        )

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        request_id = self._next_id
        self._next_id += 1
        payload = {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
            "params": params or {},
        }
        self._write_message(payload)
        response = self._read_message()
        if response.get("id") != request_id:
            raise RuntimeError(f"Unexpected response id: {response.get('id')!r}")
        if "error" in response:
            raise RuntimeError(str(response["error"]))
        result = response.get("result", {})
        if not isinstance(result, dict):
            raise RuntimeError(f"Expected object result for {method}, got {type(result).__name__}")
        return result

    def close(self) -> None:
        if self._process.poll() is None:
            self._process.terminate()
            try:
                self._process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self._process.kill()

    def _write_message(self, payload: dict[str, Any]) -> None:
        if self._process.stdin is None:
            raise RuntimeError("stdio transport has no stdin")
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        header = f"Content-Length: {len(body)}\r\n\r\n".encode("ascii")
        self._process.stdin.write(header + body)
        self._process.stdin.flush()

    def _read_message(self) -> dict[str, Any]:
        if self._process.stdout is None:
            raise RuntimeError("stdio transport has no stdout")
        headers: dict[str, str] = {}
        while True:
            line = self._process.stdout.readline()
            if not line:
                stderr = self._read_stderr()
                raise RuntimeError(f"server exited before response{stderr}")
            if line in {b"\r\n", b"\n"}:
                break
            name, value = line.decode("ascii").split(":", 1)
            headers[name.lower()] = value.strip()
        content_length = int(headers.get("content-length", "0"))
        body = self._process.stdout.read(content_length)
        return cast(dict[str, Any], json.loads(body.decode("utf-8")))

    def _read_stderr(self) -> str:
        if self._process.stderr is None:
            return ""
        try:
            data = self._process.stderr.read()
        except Exception:
            return ""
        if not data:
            return ""
        return f": {data.decode('utf-8', errors='replace')}"
