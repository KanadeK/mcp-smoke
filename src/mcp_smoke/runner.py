from __future__ import annotations

from typing import Any, Literal

from .discovery import discover
from .jsonpath import read_jsonpath
from .models import SmokeConfig, SmokeResult, Step, StepResult
from .transports import HttpTransport, McpTransport, SseTransport, StdioTransport
from .validator import validate_contract


def execute_smoke(config: SmokeConfig, dry_run: bool = False) -> SmokeResult:
    with _transport_for(config) as transport:
        transport.request(
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "mcp-smoke", "version": "0.1.0"},
            },
        )
        discovery = discover(transport)
        checks = validate_contract(discovery, config.assertions)
        steps = [] if dry_run else _run_scenarios(transport, config.scenarios)
        failed = any(item.status == "fail" for item in checks) or any(
            item.status == "fail" for item in steps
        )
    return SmokeResult(
        success=not failed,
        checks=checks,
        steps=steps,
        discovery=discovery,
    )


def _transport_for(config: SmokeConfig) -> McpTransport:
    server = config.server
    if server.transport == "stdio":
        if not server.command:
            raise ValueError("stdio transport requires server.command")
        return StdioTransport(
            command=server.command,
            args=server.args,
            env=server.env,
            timeout_seconds=server.timeout_seconds,
        )
    if server.transport == "streamable_http":
        if not server.url:
            raise ValueError("streamable_http transport requires server.url")
        return HttpTransport(server.url, timeout_seconds=server.timeout_seconds)
    if server.transport == "sse":
        if not server.url:
            raise ValueError("sse transport requires server.url")
        return SseTransport(server.url, timeout_seconds=server.timeout_seconds)
    raise ValueError(f"Unsupported transport: {server.transport}")


def _run_scenarios(transport: McpTransport, scenarios: list[Any]) -> list[StepResult]:
    results: list[StepResult] = []
    for scenario in scenarios:
        for index, step in enumerate(scenario.steps, start=1):
            results.append(_run_step(transport, scenario.name, index, step))
    return results


def _run_step(transport: McpTransport, scenario_name: str, index: int, step: Step) -> StepResult:
    try:
        response = _call_step(transport, step)
        mismatches = _expect_mismatches(response, step.expect.jsonpath)
        expected_success = step.expect.status == "success"
        status: Literal["pass", "fail"] = "pass" if expected_success and not mismatches else "fail"
        message = "Step passed." if status == "pass" else "; ".join(mismatches)
        return StepResult(
            scenario=scenario_name,
            step_index=index,
            step_type=step.type,
            status=status,
            message=message,
            response=response,
        )
    except Exception as exc:
        expected_error = step.expect.status == "error"
        return StepResult(
            scenario=scenario_name,
            step_index=index,
            step_type=step.type,
            status="pass" if expected_error else "fail",
            message=str(exc),
        )


def _call_step(transport: McpTransport, step: Step) -> dict[str, Any]:
    if step.type == "call_tool":
        if not step.tool:
            raise ValueError("call_tool step requires tool")
        return transport.request("tools/call", {"name": step.tool, "arguments": step.arguments})
    if step.type == "read_resource":
        if not step.resource:
            raise ValueError("read_resource step requires resource")
        return transport.request("resources/read", {"uri": step.resource})
    if step.type == "get_prompt":
        if not step.prompt:
            raise ValueError("get_prompt step requires prompt")
        return transport.request("prompts/get", {"name": step.prompt, "arguments": step.arguments})
    raise ValueError(f"Unsupported step type: {step.type}")


def _expect_mismatches(response: dict[str, Any], expectations: dict[str, Any]) -> list[str]:
    mismatches: list[str] = []
    for path, expected in expectations.items():
        try:
            actual = read_jsonpath(response, path)
        except Exception as exc:
            mismatches.append(f"{path} could not be read: {exc}")
            continue
        if actual != expected:
            mismatches.append(f"{path} expected {expected!r}, got {actual!r}")
    return mismatches
