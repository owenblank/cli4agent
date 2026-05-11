"""Type mapping utilities for cli4agent."""

from typing import Any, Final

# Mapping from JSON Schema types to Python types
JSON_SCHEMA_TO_PYTHON: Final[dict[str, str]] = {
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "bool",
    "array": "list",
    "object": "dict",
    "null": "None",
}

# Mapping from OpenAPI format to Python types (refines JSON types)
OPENAPI_FORMAT_TO_PYTHON: Final[dict[str, str]] = {
    "int32": "int",
    "int64": "int",
    "float": "float",
    "double": "float",
    "byte": "bytes",  # base64 encoded
    "binary": "bytes",
    "date": "str",  # ISO 8601 date format
    "date-time": "str",  # ISO 8601 datetime format
    "password": "str",
    "email": "str",
    "uuid": "str",
    "uri": "str",
    "url": "str",
}

# Mapping from JSON Schema types to argparse argument types
JSON_SCHEMA_TO_ARGPARSE: Final[dict[str, str]] = {
    "string": "str",
    "integer": "int",
    "number": "float",
    "boolean": "store_true",
    "array": "append",  # List[str]
    "object": "json",  # JSON string
    "null": "str",
}

# Python default values for each type
PYTHON_DEFAULTS: Final[dict[str, Any]] = {
    "str": '""',
    "int": "0",
    "float": "0.0",
    "bool": "False",
    "list": "[]",
    "dict": "{}",
    "bytes": 'b""',
    "None": "None",
}


def get_python_type(json_type: str, format_: str | None = None) -> str:
    """Get Python type from JSON Schema type and optional format.

    Args:
        json_type: JSON Schema type (e.g., "string", "integer")
        format_: OpenAPI format (e.g., "int64", "date-time")

    Returns:
        Python type as string (e.g., "str", "int", "float")
    """
    # Check format first (more specific)
    if format_ and format_ in OPENAPI_FORMAT_TO_PYTHON:
        return OPENAPI_FORMAT_TO_PYTHON[format_]

    # Fall back to type
    return JSON_SCHEMA_TO_PYTHON.get(json_type, "str")


def get_argparse_action(json_type: str, format_: str | None = None) -> str:
    """Get argparse action from JSON Schema type.

    Args:
        json_type: JSON Schema type
        format_: OpenAPI format (optional)

    Returns:
        Argparse action type (e.g., "store_true", "append", "store")
    """
    if json_type == "boolean":
        return "store_true"

    if json_type == "array":
        return "append"

    if json_type == "object":
        return "json"  # Custom action for JSON parsing

    return "store"


def get_python_default(python_type: str) -> str:
    """Get default value representation for a Python type.

    Args:
        python_type: Python type as string

    Returns:
        Default value as code string
    """
    return PYTHON_DEFAULTS.get(python_type, '""')


def is_optional_type(schema: dict[str, Any]) -> bool:
    """Check if a schema represents an optional type.

    In JSON Schema/OpenAPI, a property is optional if it's not required.

    Args:
        schema: JSON Schema or OpenAPI schema dict

    Returns:
        True if the type should be optional (None | T)
    """
    # If schema has nullable: true or type: [null, ...], it's optional
    if schema.get("nullable"):
        return True

    type_ = schema.get("type")
    if isinstance(type_, list):
        return "null" in type_

    return False


def get_type_hint(python_type: str, optional: bool = False) -> str:
    """Get Python type hint string.

    Args:
        python_type: Python type as string
        optional: Whether the type is optional (None | T)

    Returns:
        Type hint string (e.g., "str", "int | None", "list[str]")
    """
    if optional:
        return f"{python_type} | None"
    return python_type
