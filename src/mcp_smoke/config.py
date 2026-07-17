from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import SmokeConfig


class ConfigError(ValueError):
    """Raised when a scenario file cannot be loaded."""


def load_config(path: Path) -> SmokeConfig:
    raw = path.read_text(encoding="utf-8")
    data = _load_yaml_or_json(raw, path)
    if not isinstance(data, dict):
        raise ConfigError(f"{path} must contain a mapping at the top level")
    return SmokeConfig.model_validate(data)


def _load_yaml_or_json(raw: str, path: Path) -> Any:
    try:
        import yaml

        return yaml.safe_load(raw)
    except ModuleNotFoundError:
        pass
    except Exception as exc:  # pragma: no cover - exercised when PyYAML is installed
        raise ConfigError(f"Could not parse {path}: {exc}") from exc

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return _parse_small_yaml(raw)


def _parse_small_yaml(raw: str) -> Any:
    """Parse the small YAML subset used by mcp-smoke examples.

    This fallback keeps the CLI usable in constrained environments. Production
    installs use PyYAML from project dependencies.
    """

    lines = [
        line.rstrip()
        for line in raw.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    value, next_index = _parse_block(lines, 0, 0)
    if next_index != len(lines):
        raise ConfigError(f"Could not parse line: {lines[next_index]}")
    return value


def _parse_block(lines: list[str], index: int, indent: int) -> tuple[Any, int]:
    if index >= len(lines):
        return {}, index
    stripped = lines[index].lstrip()
    if stripped.startswith("- "):
        return _parse_list(lines, index, indent)
    return _parse_mapping(lines, index, indent)


def _parse_mapping(lines: list[str], index: int, indent: int) -> tuple[dict[str, Any], int]:
    result: dict[str, Any] = {}
    while index < len(lines):
        line = lines[index]
        current_indent = len(line) - len(line.lstrip(" "))
        if current_indent < indent:
            break
        if current_indent > indent:
            raise ConfigError(f"Unexpected indentation: {line}")
        stripped = line.strip()
        if stripped.startswith("- "):
            break
        key, value = _split_key_value(stripped)
        if value is None:
            child, index = _parse_block(lines, index + 1, indent + 2)
            result[key] = child
        else:
            result[key] = _parse_scalar(value)
            index += 1
    return result, index


def _parse_list(lines: list[str], index: int, indent: int) -> tuple[list[Any], int]:
    result: list[Any] = []
    while index < len(lines):
        line = lines[index]
        current_indent = len(line) - len(line.lstrip(" "))
        if current_indent < indent:
            break
        if current_indent != indent or not line.strip().startswith("- "):
            break
        item_text = line.strip()[2:].strip()
        if not item_text:
            child, index = _parse_block(lines, index + 1, indent + 2)
            result.append(child)
            continue
        if ":" in item_text and not _looks_quoted(item_text):
            key, value = _split_key_value(item_text)
            item: dict[str, Any] = {}
            if value is None:
                child, index = _parse_block(lines, index + 1, indent + 2)
                item[key] = child
            else:
                item[key] = _parse_scalar(value)
                index += 1
            while index < len(lines):
                next_line = lines[index]
                next_indent = len(next_line) - len(next_line.lstrip(" "))
                if next_indent < indent + 2 or next_line.strip().startswith("- "):
                    break
                child_key, child_value = _split_key_value(next_line.strip())
                if child_value is None:
                    child, index = _parse_block(lines, index + 1, next_indent + 2)
                    item[child_key] = child
                else:
                    item[child_key] = _parse_scalar(child_value)
                    index += 1
            result.append(item)
        else:
            result.append(_parse_scalar(item_text))
            index += 1
    return result, index


def _split_key_value(text: str) -> tuple[str, str | None]:
    if ":" not in text:
        raise ConfigError(f"Expected key/value pair: {text}")
    key, value = text.split(":", 1)
    key = key.strip().strip("\"'")
    value = value.strip()
    return key, value if value else None


def _parse_scalar(value: str) -> Any:
    value = value.strip()
    if value in {"[]", ""}:
        return []
    if value in {"{}"}:
        return {}
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.lower() in {"null", "none"}:
        return None
    if _looks_quoted(value):
        return value[1:-1]
    try:
        return int(value)
    except ValueError:
        return value


def _looks_quoted(value: str) -> bool:
    return (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    )
