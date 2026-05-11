"""Utility functions for claude-code-cli."""

import json
import re
from typing import Any


def parse_json_arg(arg: str) -> dict:
    """Parse JSON argument string.

    Args:
        arg: JSON string or file path

    Returns:
        Parsed dict

    Raises:
        ValueError: If parsing fails
    """
    arg = arg.strip()

    # Try loading as JSON
    try:
        return json.loads(arg)
    except json.JSONDecodeError:
        pass

    # Try reading as file
    encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
    for encoding in encodings:
        try:
            with open(arg, "r", encoding=encoding) as f:
                return json.load(f)
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
    raise ValueError(f"Failed to parse JSON argument: {arg}")


def parse_list_arg(arg: str) -> list:
    """Parse list argument (comma-separated).

    Args:
        arg: Comma-separated string

    Returns:
        List of values
    """
    if not arg:
        return []
    return [item.strip() for item in arg.split(",")]


def build_nested_data(body_params: list[tuple[str, Any]]) -> dict:
    """Build nested data structure from flattened arguments.

    This function takes a list of (json_path, value) tuples and builds
    a nested dictionary structure. For example:
        ("user.name", "John") -> {"user": {"name": "John"}}
        ("tags", ["tag1", "tag2"]) -> {"tags": ["tag1", "tag2"]}

    Args:
        body_params: List of (json_path, value) tuples

    Returns:
        Nested dictionary with expanded params
    """
    data = {}

    for json_path, value in body_params:
        if value is None:
            continue

        # Split by '.' and build nested structure
        parts = json_path.split('.')
        current = data

        for part in parts[:-1]:
            if part not in current:
                current[part] = {}
            elif not isinstance(current[part], dict):
                # If path exists but not a dict, replace it
                current[part] = {}
            current = current[part]

        # Handle array values (from append action)
        # If value is already a list, use it directly
        # If the path already exists and is a list, extend it
        if parts[-1] in current and isinstance(current[parts[-1]], list):
            if isinstance(value, list):
                current[parts[-1]].extend(value)
            else:
                current[parts[-1]].append(value)
        else:
            current[parts[-1]] = value

    return data
