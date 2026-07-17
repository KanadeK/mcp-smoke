from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .config import ConfigError, load_config
from .models import dump_model
from .report import write_reports
from .runner import execute_smoke


def main(argv: list[str] | None = None) -> None:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "test":
            _test(args)
        elif args.command == "inspect":
            _inspect(args)
        elif args.command == "init":
            _init(args)
        else:
            parser.print_help()
    except (ConfigError, ValueError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="mcp-smoke", description=__doc__)
    parser.add_argument("--version", action="version", version=f"mcp-smoke {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    test = subparsers.add_parser("test", help="Run smoke and contract tests.")
    test.add_argument("config", type=Path)
    test.add_argument("-o", "--output-dir", type=Path, default=Path("artifacts"))
    test.add_argument("--fail-on-warning", action="store_true")

    inspect = subparsers.add_parser("inspect", help="Discover server capabilities and print JSON.")
    inspect.add_argument("config", type=Path)

    init = subparsers.add_parser("init", help="Write a starter scenario file.")
    init.add_argument("path", nargs="?", type=Path, default=Path("mcp-smoke.yaml"))
    init.add_argument("--force", action="store_true")
    return parser


def _test(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    result = execute_smoke(config)
    write_reports(result, args.output_dir)
    print(f"Summary: {result.summary()}")
    print(f"Reports written to {args.output_dir}")
    if not result.success or (args.fail_on_warning and result.warnings):
        raise SystemExit(1)


def _inspect(args: argparse.Namespace) -> None:
    config = load_config(args.config)
    result = execute_smoke(config, dry_run=True)
    print(json.dumps(dump_model(result.discovery), ensure_ascii=False, indent=2))


def _init(args: argparse.Namespace) -> None:
    if args.path.exists() and not args.force:
        raise RuntimeError(f"{args.path} already exists. Use --force to overwrite it.")
    args.path.write_text(_starter_config(), encoding="utf-8")
    print(f"Wrote {args.path}")


def _starter_config() -> str:
    return """server:
  transport: stdio
  command: python
  args:
    - examples/fake_server.py

assertions:
  require_tools:
    - ping
  require_resources: []
  require_prompts: []

scenarios:
  - name: ping tool should return pong
    steps:
      - type: call_tool
        tool: ping
        arguments:
          message: hello
        expect:
          status: success
          jsonpath:
            "$.content[0].text": "pong: hello"
"""
