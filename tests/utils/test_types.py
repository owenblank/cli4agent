"""Tests for type utilities."""

import pytest

from cli4agent.utils.types import (
    get_argparse_action,
    get_python_default,
    get_python_type,
    get_type_hint,
    is_optional_type,
)


class TestGetPythonType:
    """Tests for get_python_type."""

    def test_basic_types(self):
        assert get_python_type("string") == "str"
        assert get_python_type("integer") == "int"
        assert get_python_type("number") == "float"
        assert get_python_type("boolean") == "bool"
        assert get_python_type("array") == "list"
        assert get_python_type("object") == "dict"

    def test_with_format(self):
        assert get_python_type("integer", "int32") == "int"
        assert get_python_type("integer", "int64") == "int"
        assert get_python_type("number", "float") == "float"
        assert get_python_type("number", "double") == "float"
        assert get_python_type("string", "date-time") == "str"
        assert get_python_type("string", "uuid") == "str"


class TestGetArgparseAction:
    """Tests for get_argparse_action."""

    def test_basic_types(self):
        assert get_argparse_action("string") == "store"
        assert get_argparse_action("integer") == "store"
        assert get_argparse_action("number") == "store"
        assert get_argparse_action("boolean") == "store_true"
        assert get_argparse_action("array") == "append"


class TestGetPythonDefault:
    """Tests for get_python_default."""

    def test_basic_types(self):
        assert get_python_default("str") == '""'
        assert get_python_default("int") == "0"
        assert get_python_default("float") == "0.0"
        assert get_python_default("bool") == "False"
        assert get_python_default("list") == "[]"
        assert get_python_default("dict") == "{}"
        assert get_python_default("None") == "None"


class TestIsOptionalType:
    """Tests for is_optional_type."""

    def test_not_optional(self):
        assert is_optional_type({"type": "string"}) is False
        assert is_optional_type({"type": "integer"}) is False

    def test_nullable(self):
        assert is_optional_type({"type": "string", "nullable": True}) is True
        assert is_optional_type({"type": "integer", "nullable": True}) is True

    def test_type_array(self):
        assert is_optional_type({"type": ["string", "null"]}) is True
        assert is_optional_type({"type": ["null", "integer"]}) is True


class TestGetTypeHint:
    """Tests for get_type_hint."""

    def test_required(self):
        assert get_type_hint("str", False) == "str"
        assert get_type_hint("int", False) == "int"

    def test_optional(self):
        assert get_type_hint("str", True) == "str | None"
        assert get_type_hint("int", True) == "int | None"
