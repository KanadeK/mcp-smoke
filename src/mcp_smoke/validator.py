from __future__ import annotations

from .models import Assertions, CheckResult, DiscoveryResult


def validate_contract(discovery: DiscoveryResult, assertions: Assertions) -> list[CheckResult]:
    checks: list[CheckResult] = []
    checks.extend(_required("tool", assertions.require_tools, discovery.names_for("tools")))
    checks.extend(
        _required("resource", assertions.require_resources, discovery.names_for("resources"))
    )
    checks.extend(_required("prompt", assertions.require_prompts, discovery.names_for("prompts")))
    for capability in [*discovery.tools, *discovery.resources, *discovery.prompts]:
        checks.append(
            CheckResult(
                name=f"schema:{capability.name}",
                status="pass" if capability.name else "fail",
                message="Capability has a stable name.",
                details={"schema_keys": sorted(capability.schema_.keys())},
            )
        )
    return checks


def _required(kind: str, required: list[str], available: set[str]) -> list[CheckResult]:
    checks: list[CheckResult] = []
    for name in required:
        exists = name in available
        checks.append(
            CheckResult(
                name=f"required:{kind}:{name}",
                status="pass" if exists else "fail",
                message=f"Required {kind} {name!r} {'is available' if exists else 'is missing'}.",
            )
        )
    return checks
