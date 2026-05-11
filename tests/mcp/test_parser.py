"""Tests for MCP parser."""

import pytest

from cli4agent.mcp.parser import parse_json_schema_type, parse_tool_property, parse_tool
from cli4agent.model.command import Parameter


class TestParseJsonSchemaType:
    """Test parse_json_schema_type function."""

    def test_parse_string_type(self):
        """Test parsing a simple string type."""
        schema = {"type": "string"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "str"
        assert is_optional is False

    def test_parse_integer_type(self):
        """Test parsing an integer type."""
        schema = {"type": "integer"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "int"
        assert is_optional is False

    def test_parse_number_type(self):
        """Test parsing a number type."""
        schema = {"type": "number"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "float"
        assert is_optional is False

    def test_parse_boolean_type(self):
        """Test parsing a boolean type."""
        schema = {"type": "boolean"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "bool"
        assert is_optional is False

    def test_parse_array_type(self):
        """Test parsing an array type."""
        schema = {"type": "array"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "list"
        assert is_optional is False

    def test_parse_object_type(self):
        """Test parsing an object type."""
        schema = {"type": "object"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "dict"
        assert is_optional is False

    def test_parse_nullable_type(self):
        """Test parsing a nullable type."""
        schema = {"type": "string", "nullable": True}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "str"
        assert is_optional is True

    def test_parse_type_array_with_null(self):
        """Test parsing a type array with null (JSON Schema union type)."""
        schema = {"type": ["null", "string"]}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "str"
        assert is_optional is True

    def test_parse_type_array_null_first(self):
        """Test parsing a type array with null first."""
        schema = {"type": ["null", "integer"]}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "int"
        assert is_optional is True

    def test_parse_type_array_multiple_types(self):
        """Test parsing a type array with multiple non-null types."""
        schema = {"type": ["null", "string", "integer"]}
        python_type, is_optional = parse_json_schema_type(schema)

        # Should return the first non-null type
        assert python_type == "str"
        assert is_optional is True

    def test_parse_type_array_only_null(self):
        """Test parsing a type array with only null."""
        schema = {"type": ["null", "null"]}
        python_type, is_optional = parse_json_schema_type(schema)

        # Should default to str if all are null
        assert python_type == "str"
        assert is_optional is True

    def test_parse_with_format(self):
        """Test parsing type with format hint."""
        schema = {"type": "string", "format": "date-time"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "str"
        assert is_optional is False

    def test_parse_integer_with_int64_format(self):
        """Test parsing integer with int64 format."""
        schema = {"type": "integer", "format": "int64"}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "int"
        assert is_optional is False

    def test_parse_default_type(self):
        """Test parsing with missing type defaults to string."""
        schema = {}
        python_type, is_optional = parse_json_schema_type(schema)

        assert python_type == "str"
        assert is_optional is False


class TestParseToolProperty:
    """Test parse_tool_property function."""

    def test_parse_required_string_property(self):
        """Test parsing a required string property."""
        schema = {
            "type": "string",
            "description": "User name"
        }
        param = parse_tool_property("username", schema, required=True)

        assert param.name == "username"
        assert param.type == "str"
        assert param.json_type == "string"
        assert param.required is True
        assert param.description == "User name"
        assert param.param_type == "query"
        assert param.format is None
        assert param.enum is None

    def test_parse_optional_integer_property(self):
        """Test parsing an optional integer property."""
        schema = {
            "type": "integer",
            "description": "User age"
        }
        param = parse_tool_property("age", schema, required=False)

        assert param.name == "age"
        assert param.type == "int"
        assert param.json_type == "integer"
        assert param.required is False
        assert param.description == "User age"

    def test_parse_boolean_property(self):
        """Test parsing a boolean property."""
        schema = {
            "type": "boolean",
            "description": "Active status"
        }
        param = parse_tool_property("active", schema, required=True)

        assert param.name == "active"
        assert param.type == "bool"
        assert param.json_type == "boolean"
        assert param.required is True

    def test_parse_array_property(self):
        """Test parsing an array property."""
        schema = {
            "type": "array",
            "description": "List of tags"
        }
        param = parse_tool_property("tags", schema, required=False)

        assert param.name == "tags"
        assert param.type == "list"
        assert param.json_type == "array"
        assert param.required is False

    def test_parse_property_with_default(self):
        """Test parsing a property with default value."""
        schema = {
            "type": "string",
            "default": "default_value",
            "description": "A string with default"
        }
        param = parse_tool_property("config", schema, required=False)

        assert param.name == "config"
        assert param.default == "default_value"

    def test_parse_property_with_enum(self):
        """Test parsing a property with enum values."""
        schema = {
            "type": "string",
            "enum": ["option1", "option2", "option3"],
            "description": "Select option"
        }
        param = parse_tool_property("option", schema, required=True)

        assert param.name == "option"
        assert param.enum == ["option1", "option2", "option3"]

    def test_parse_nullable_property(self):
        """Test parsing a nullable property."""
        schema = {
            "type": "string",
            "nullable": True,
            "description": "Optional string"
        }
        param = parse_tool_property("optional_field", schema, required=True)

        # Required + nullable = optional
        assert param.name == "optional_field"
        assert param.required is False

    def test_parse_property_with_format(self):
        """Test parsing a property with format."""
        schema = {
            "type": "string",
            "format": "date-time",
            "description": "Timestamp"
        }
        param = parse_tool_property("timestamp", schema, required=False)

        assert param.name == "timestamp"
        assert param.format == "date-time"

    def test_parse_property_without_description(self):
        """Test parsing a property without description."""
        schema = {"type": "string"}
        param = parse_tool_property("field", schema, required=False)

        assert param.name == "field"
        assert param.description == ""

    def test_parse_required_with_nullable_type(self):
        """Test that required=True with nullable schema results in optional=False."""
        schema = {
            "type": "string",
            "nullable": True
        }
        param = parse_tool_property("field", schema, required=True)

        # required=True but nullable=True should make it optional
        assert param.required is False

    def test_parse_number_property(self):
        """Test parsing a number property."""
        schema = {
            "type": "number",
            "description": "Price"
        }
        param = parse_tool_property("price", schema, required=True)

        assert param.name == "price"
        assert param.type == "float"
        assert param.json_type == "number"


class TestParseTool:
    """Test parse_tool function."""

    def test_parse_simple_tool(self):
        """Test parsing a simple tool with no parameters."""
        tool_def = {
            "name": "hello_world",
            "description": "Say hello to the world",
            "inputSchema": {
                "type": "object",
                "properties": {}
            }
        }
        command = parse_tool(tool_def)

        assert command.name == "hello-world"  # Converted to kebab-case
        assert command.description == "Say hello to the world"
        assert command.original_name == "hello_world"
        assert command.tool_name == "hello_world"
        assert len(command.parameters) == 0
        assert command.has_body is False
        assert command.response_type == "dict"

    def test_parse_tool_with_parameters(self):
        """Test parsing a tool with multiple parameters."""
        tool_def = {
            "name": "get_user",
            "description": "Get user information",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "user_id": {
                        "type": "string",
                        "description": "User ID"
                    },
                    "include_details": {
                        "type": "boolean",
                        "description": "Include detailed information"
                    }
                },
                "required": ["user_id"]
            }
        }
        command = parse_tool(tool_def)

        assert command.name == "get-user"  # Converted to kebab-case
        assert len(command.parameters) == 2

        # Check user_id parameter
        user_id = next(p for p in command.parameters if p.name == "user_id")
        assert user_id.required is True
        assert user_id.type == "str"

        # Check include_details parameter
        details = next(p for p in command.parameters if p.name == "include_details")
        assert details.required is False
        assert details.type == "bool"

    def test_parse_tool_with_all_parameter_types(self):
        """Test parsing a tool with various parameter types."""
        tool_def = {
            "name": "complex_tool",
            "description": "A tool with various parameter types",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "count": {"type": "integer"},
                    "ratio": {"type": "number"},
                    "active": {"type": "boolean"},
                    "tags": {"type": "array"},
                    "metadata": {"type": "object"},
                    "optional_field": {"type": "string", "nullable": True}
                },
                "required": ["name", "count"]
            }
        }
        command = parse_tool(tool_def)

        assert len(command.parameters) == 7

        # Check each parameter type
        params = {p.name: p for p in command.parameters}

        assert params["name"].type == "str"
        assert params["name"].required is True

        assert params["count"].type == "int"
        assert params["count"].required is True

        assert params["ratio"].type == "float"
        assert params["ratio"].required is False

        assert params["active"].type == "bool"
        assert params["active"].required is False

        assert params["tags"].type == "list"
        assert params["tags"].required is False

        assert params["metadata"].type == "dict"
        assert params["metadata"].required is False

        assert params["optional_field"].type == "str"
        assert params["optional_field"].required is False  # Due to nullable

    def test_parse_tool_with_nested_properties(self):
        """Test parsing a tool with nested object properties."""
        tool_def = {
            "name": "create_user",
            "description": "Create a new user",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "username": {
                        "type": "string",
                        "description": "Username"
                    },
                    "profile": {
                        "type": "object",
                        "description": "User profile",
                        "properties": {
                            "bio": {"type": "string"},
                            "age": {"type": "integer"}
                        }
                    }
                },
                "required": ["username"]
            }
        }
        command = parse_tool(tool_def)

        # Note: Current implementation doesn't expand nested properties
        # It treats the nested object as a single dict parameter
        assert len(command.parameters) == 2

        params = {p.name: p for p in command.parameters}
        assert "username" in params
        assert "profile" in params
        assert params["profile"].type == "dict"

    def test_parse_tool_with_enum_parameters(self):
        """Test parsing a tool with enum parameters."""
        tool_def = {
            "name": "search",
            "description": "Search items",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "sort_order": {
                        "type": "string",
                        "enum": ["asc", "desc"],
                        "description": "Sort order"
                    },
                    "filter_type": {
                        "type": "string",
                        "enum": ["active", "inactive", "all"]
                    }
                },
                "required": ["sort_order"]
            }
        }
        command = parse_tool(tool_def)

        assert len(command.parameters) == 2

        params = {p.name: p for p in command.parameters}
        assert params["sort_order"].enum == ["asc", "desc"]
        assert params["sort_order"].required is True
        assert params["filter_type"].enum == ["active", "inactive", "all"]
        assert params["filter_type"].required is False

    def test_parse_tool_with_array_type_parameters(self):
        """Test parsing a tool with array type parameters."""
        tool_def = {
            "name": "process_items",
            "description": "Process a list of items",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "items": {
                        "type": "array",
                        "description": "List of items to process",
                        "items": {"type": "string"}
                    },
                    "count": {
                        "type": "integer"
                    }
                },
                "required": ["items"]
            }
        }
        command = parse_tool(tool_def)

        assert len(command.parameters) == 2

        params = {p.name: p for p in command.parameters}
        assert params["items"].type == "list"
        assert params["items"].required is True
        assert params["count"].type == "int"
        assert params["count"].required is False

    def test_parse_tool_with_default_values(self):
        """Test parsing a tool with default parameter values."""
        tool_def = {
            "name": "configure",
            "description": "Configure settings",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "timeout": {
                        "type": "integer",
                        "default": 30,
                        "description": "Timeout in seconds"
                    },
                    "retries": {
                        "type": "integer",
                        "default": 3
                    },
                    "enabled": {
                        "type": "boolean",
                        "default": True
                    }
                }
            }
        }
        command = parse_tool(tool_def)

        assert len(command.parameters) == 3

        params = {p.name: p for p in command.parameters}
        assert params["timeout"].default == 30
        assert params["retries"].default == 3
        assert params["enabled"].default is True

    def test_parse_tool_without_description(self):
        """Test parsing a tool without description."""
        tool_def = {
            "name": "mystery_tool",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "param": {"type": "string"}
                }
            }
        }
        command = parse_tool(tool_def)

        assert command.name == "mystery-tool"  # Converted to kebab-case
        assert command.description == ""

    def test_parse_tool_with_empty_input_schema(self):
        """Test parsing a tool with minimal input schema."""
        tool_def = {
            "name": "simple_tool",
            "description": "Simple tool"
        }
        command = parse_tool(tool_def)

        assert command.name == "simple-tool"  # Converted to kebab-case
        assert len(command.parameters) == 0
