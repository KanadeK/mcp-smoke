from __future__ import annotations

from typing import Any

from .models import Capability, DiscoveryResult
from .transports import McpTransport


def discover(transport: McpTransport) -> DiscoveryResult:
    return DiscoveryResult(
        tools=_capabilities(transport.request("tools/list").get("tools", [])),
        resources=_capabilities(transport.request("resources/list").get("resources", [])),
        prompts=_capabilities(transport.request("prompts/list").get("prompts", [])),
    )


def _capabilities(items: Any) -> list[Capability]:
    if not isinstance(items, list):
        return []
    capabilities: list[Capability] = []
    for item in items:
        if not isinstance(item, dict) or not item.get("name"):
            continue
        schema = item.get("inputSchema") or item.get("schema") or {}
        capabilities.append(
            Capability(
                name=str(item["name"]),
                description=item.get("description"),
                schema=schema if isinstance(schema, dict) else {},
            )
        )
    return capabilities
