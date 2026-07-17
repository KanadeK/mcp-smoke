from __future__ import annotations

from typing import Any


def read_jsonpath(data: Any, path: str) -> Any:
    if not path.startswith("$"):
        raise ValueError(f"JSONPath must start with '$': {path}")
    current = data
    index = 1
    while index < len(path):
        if path[index] == ".":
            index += 1
            start = index
            while index < len(path) and path[index] not in ".[":
                index += 1
            key = path[start:index]
            if not isinstance(current, dict) or key not in current:
                raise KeyError(key)
            current = current[key]
        elif path[index] == "[":
            end = path.index("]", index)
            item = int(path[index + 1 : end])
            if not isinstance(current, list):
                raise TypeError(f"{path[:index]} is not a list")
            current = current[item]
            index = end + 1
        else:
            raise ValueError(f"Unsupported JSONPath segment in {path!r}")
    return current
