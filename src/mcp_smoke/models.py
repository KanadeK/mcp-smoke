from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

TransportType = Literal["stdio", "sse", "streamable_http"]
StepType = Literal["call_tool", "read_resource", "get_prompt"]
CheckStatus = Literal["pass", "fail", "warn"]


class ServerConfig(BaseModel):
    transport: TransportType
    command: str | None = None
    args: list[str] = Field(default_factory=list)
    url: str | None = None
    env: dict[str, str] = Field(default_factory=dict)
    timeout_seconds: float = 10.0


class StepExpectation(BaseModel):
    status: Literal["success", "error"] = "success"
    jsonpath: dict[str, Any] = Field(default_factory=dict)


class Step(BaseModel):
    type: StepType
    tool: str | None = None
    resource: str | None = None
    prompt: str | None = None
    arguments: dict[str, Any] = Field(default_factory=dict)
    expect: StepExpectation = Field(default_factory=StepExpectation)


class Scenario(BaseModel):
    name: str
    steps: list[Step] = Field(default_factory=list)


class Assertions(BaseModel):
    require_tools: list[str] = Field(default_factory=list)
    require_resources: list[str] = Field(default_factory=list)
    require_prompts: list[str] = Field(default_factory=list)


class SmokeConfig(BaseModel):
    server: ServerConfig
    assertions: Assertions = Field(default_factory=Assertions)
    scenarios: list[Scenario] = Field(default_factory=list)


class Capability(BaseModel):
    name: str
    description: str | None = None
    schema_: dict[str, Any] = Field(default_factory=dict, alias="schema")


class DiscoveryResult(BaseModel):
    tools: list[Capability] = Field(default_factory=list)
    resources: list[Capability] = Field(default_factory=list)
    prompts: list[Capability] = Field(default_factory=list)

    def names_for(self, kind: Literal["tools", "resources", "prompts"]) -> set[str]:
        return {item.name for item in getattr(self, kind)}


class CheckResult(BaseModel):
    name: str
    status: CheckStatus
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class StepResult(BaseModel):
    scenario: str
    step_index: int
    step_type: StepType
    status: CheckStatus
    message: str
    response: dict[str, Any] = Field(default_factory=dict)


class SmokeResult(BaseModel):
    success: bool
    checks: list[CheckResult] = Field(default_factory=list)
    steps: list[StepResult] = Field(default_factory=list)
    discovery: DiscoveryResult = Field(default_factory=DiscoveryResult)
    warnings: list[str] = Field(default_factory=list)

    @property
    def total_checks(self) -> int:
        return len(self.checks) + len(self.steps)

    @property
    def failed_checks(self) -> int:
        failed_contracts = sum(1 for item in self.checks if item.status == "fail")
        failed_steps = sum(1 for item in self.steps if item.status == "fail")
        return failed_contracts + failed_steps

    def summary(self) -> str:
        return f"{self.failed_checks}/{self.total_checks} checks failed"


def dump_model(model: BaseModel) -> dict[str, Any]:
    return model.model_dump(by_alias=True)
