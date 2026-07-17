import subprocess
import sys
from pathlib import Path


def test_cli_returns_zero(tmp_path: Path) -> None:
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "mcp_smoke",
            "test",
            "examples/basic.yaml",
            "-o",
            str(tmp_path / "artifacts"),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert proc.returncode == 0, proc.stderr
    assert "Summary:" in proc.stdout
    assert (tmp_path / "artifacts" / "report.html").exists()
    assert (tmp_path / "artifacts" / "badge.svg").exists()
