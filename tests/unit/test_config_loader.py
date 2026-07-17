from pathlib import Path

from mcp_smoke.config import load_config


def test_load_basic_config() -> None:
    cfg = load_config(Path("examples/basic.yaml"))

    assert cfg.server.transport == "stdio"
    assert "ping" in cfg.assertions.require_tools
    assert len(cfg.scenarios) == 1
