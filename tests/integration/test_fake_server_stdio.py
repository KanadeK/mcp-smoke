from pathlib import Path

from mcp_smoke.config import load_config
from mcp_smoke.runner import execute_smoke


def test_fake_server_stdio_smoke() -> None:
    cfg = load_config(Path("examples/basic.yaml"))
    result = execute_smoke(cfg)

    assert result.success is True
    assert result.failed_checks == 0
    assert result.discovery.tools[0].name == "ping"
