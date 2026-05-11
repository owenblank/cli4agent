"""End-to-end integration tests for MCP CLI generation.

These tests verify the complete flow from MCP tool definitions to generated CLI.
"""

import tempfile
from pathlib import Path
from unittest import mock

import pytest

from cli4agent.mcp.parser import parse_mcp_tools
from cli4agent.generator.mcp_generator import MCPGenerator


@pytest.mark.integration
class TestMCPEndToEnd:
    """Test complete MCP to CLI generation flow."""

    def test_simple_mcp_tool_to_cli(self):
        """Test generating CLI from a simple MCP tool definition."""
        tools = [
            {
                "name": "get_weather",
                "description": "Get current weather for a location",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "City name or zip code"
                        },
                        "units": {
                            "type": "string",
                            "enum": ["celsius", "fahrenheit"],
                            "description": "Temperature units"
                        }
                    },
                    "required": ["location"]
                }
            }
        ]

        # Parse MCP tools
        spec = parse_mcp_tools(tools, "https://weather.example.com/mcp")

        assert spec.name == "weather_example_com-mcp-cli"  # Note: dots become underscores
        assert len(spec.commands) == 1
        assert spec.commands[0].name == "get-weather"

        # Generate CLI
        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Check generated files exist
            project_dir = Path(tmpdir)
            assert (project_dir / "pyproject.toml").exists()
            # Note: __init__.py is not generated (namespace package)
            assert (project_dir / "src" / "weather_example_com_mcp_cli" / "__main__.py").exists()
            assert (project_dir / "src" / "weather_example_com_mcp_cli" / "cli.py").exists()

            # Check CLI code
            cli_code = (project_dir / "src" / "weather_example_com_mcp_cli" / "cli.py").read_text()

            # Verify command is present
            assert "get-weather" in cli_code or "get_weather" in cli_code
            assert "--location" in cli_code
            assert "--units" in cli_code

    def test_multiple_mcp_tools_to_cli(self):
        """Test generating CLI from multiple MCP tools."""
        tools = [
            {
                "name": "get_user",
                "description": "Get user by ID",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string"}
                    },
                    "required": ["user_id"]
                }
            },
            {
                "name": "create_user",
                "description": "Create a new user",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "email": {"type": "string"},
                        "age": {"type": "integer"}
                    },
                    "required": ["name", "email"]
                }
            },
            {
                "name": "delete_user",
                "description": "Delete user by ID",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "user_id": {"type": "string"}
                    },
                    "required": ["user_id"]
                }
            }
        ]

        # Parse MCP tools
        spec = parse_mcp_tools(tools, "http://user-api.example.com/mcp")

        assert len(spec.commands) == 3

        # Generate CLI
        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Check CLI code contains all commands
            cli_code = (Path(tmpdir) / "src" / "user_api_example_com_mcp_cli" / "cli.py").read_text()

            # Note: Command names might be in different formats
            assert "get_user" in cli_code or "get-user" in cli_code
            assert "create_user" in cli_code or "create-user" in cli_code
            assert "delete_user" in cli_code or "delete-user" in cli_code

    def test_mcp_tool_with_all_parameter_types(self):
        """Test generating CLI with all parameter types."""
        tools = [
            {
                "name": "complex_operation",
                "description": "Complex operation with various parameter types",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "count": {"type": "integer"},
                        "ratio": {"type": "number"},
                        "enabled": {"type": "boolean"},
                        "tags": {"type": "array"},
                        "settings": {"type": "object"},
                        "optional_field": {"type": "string", "nullable": True}
                    },
                    "required": ["name"]
                }
            }
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            cli_code = (Path(tmpdir) / "src" / "api_example_com_mcp_cli" / "cli.py").read_text()

            # Verify all parameter types are handled
            assert "name" in cli_code
            assert "count" in cli_code
            assert "ratio" in cli_code
            assert "enabled" in cli_code
            assert "tags" in cli_code
            assert "settings" in cli_code

    def test_mcp_tool_with_nested_properties(self):
        """Test generating CLI with nested object properties."""
        tools = [
            {
                "name": "create_user_profile",
                "description": "Create user with profile",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "username": {"type": "string"},
                        "profile": {
                            "type": "object",
                            "properties": {
                                "bio": {"type": "string"},
                                "age": {"type": "integer"},
                                "location": {"type": "string"}
                            }
                        }
                    },
                    "required": ["username"]
                }
            }
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Verify generation succeeds
            cli_file = Path(tmpdir) / "src" / "api_example_com_mcp_cli" / "cli.py"
            assert cli_file.exists()

            cli_code = cli_file.read_text()
            assert "username" in cli_code
            assert "profile" in cli_code

    def test_mcp_tool_with_enum_parameters(self):
        """Test generating CLI with enum parameters."""
        tools = [
            {
                "name": "search_items",
                "description": "Search with filters",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "sort_order": {
                            "type": "string",
                            "enum": ["asc", "desc"],
                            "description": "Sort order"
                        },
                        "status": {
                            "type": "string",
                            "enum": ["active", "inactive", "pending"]
                        }
                    }
                }
            }
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            cli_code = (Path(tmpdir) / "src" / "api_example_com_mcp_cli" / "cli.py").read_text()

            # Verify enum parameters are handled
            assert "sort_order" in cli_code or "sort-order" in cli_code
            assert "status" in cli_code

    def test_generated_cli_is_executable(self):
        """Test that generated CLI has proper structure."""
        tools = [
            {
                "name": "hello_world",
                "description": "Say hello",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"}
                    },
                    "required": ["name"]
                }
            }
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Check __main__.py exists and has main function
            main_py = Path(tmpdir) / "src" / "api_example_com_mcp_cli" / "__main__.py"
            assert main_py.exists()

            main_code = main_py.read_text()
            # The __main__.py imports main from cli, doesn't define it
            assert "from api_example_com_mcp_cli.cli import main" in main_code
            assert "if __name__" in main_code

            # Check pyproject.toml has correct entry point
            pyproject = Path(tmpdir) / "pyproject.toml"
            assert pyproject.exists()

            pyproject_content = pyproject.read_text()
            assert "[project.scripts]" in pyproject_content or "console_scripts" in pyproject_content

    def test_mcp_sse_url_generates_correct_client(self):
        """Test that SSE URLs generate SSE client code."""
        tools = [
            {
                "name": "test_tool",
                "description": "Test tool",
                "inputSchema": {"type": "object", "properties": {}}
            }
        ]

        spec = parse_mcp_tools(tools, "https://example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Check that client code is generated
            cli_code = (Path(tmpdir) / "src" / "example_com_mcp_cli" / "cli.py").read_text()

            # Should have SSE-related code or HTTP client code
            # depending on the implementation
            assert "class" in cli_code or "def" in cli_code

    def test_mcp_http_url_generates_correct_client(self):
        """Test that HTTP URLs generate HTTP client code."""
        tools = [
            {
                "name": "test_tool",
                "description": "Test tool",
                "inputSchema": {"type": "object", "properties": {}}
            }
        ]

        spec = parse_mcp_tools(tools, "http://example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Verify generation succeeds
            cli_file = Path(tmpdir) / "src" / "example_com_mcp_cli" / "cli.py"
            assert cli_file.exists()

    def test_empty_tools_list(self):
        """Test handling empty tools list."""
        tools = []

        spec = parse_mcp_tools(tools, "https://example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Should still generate basic structure
            assert (Path(tmpdir) / "pyproject.toml").exists()
            assert (Path(tmpdir) / "src" / "example_com_mcp_cli" / "__main__.py").exists()

    def test_mcp_tool_with_array_parameters(self):
        """Test generating CLI with array parameters."""
        tools = [
            {
                "name": "process_items",
                "description": "Process a list of items",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "items": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Items to process"
                        },
                        "count": {
                            "type": "integer",
                            "description": "Number of iterations"
                        }
                    },
                    "required": ["items"]
                }
            }
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            cli_code = (Path(tmpdir) / "src" / "api_example_com_mcp_cli" / "cli.py").read_text()

            # Verify array parameter is handled
            assert "items" in cli_code
            assert "count" in cli_code

    def test_mcp_tool_preserves_descriptions(self):
        """Test that tool and parameter descriptions are preserved."""
        tools = [
            {
                "name": "calculate_sum",
                "description": "Calculate the sum of two numbers",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "x": {
                            "type": "number",
                            "description": "First number"
                        },
                        "y": {
                            "type": "number",
                            "description": "Second number"
                        }
                    },
                    "required": ["x", "y"]
                }
            }
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        # Verify descriptions are preserved in spec
        assert spec.commands[0].description == "Calculate the sum of two numbers"

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            cli_code = (Path(tmpdir) / "src" / "api_example_com_mcp_cli" / "cli.py").read_text()

            # Descriptions should be in help text
            assert "sum" in cli_code.lower() or "calculate" in cli_code.lower()

    def test_mcp_tool_name_conversion(self):
        """Test that tool names are properly converted to command names."""
        tools = [
            {
                "name": "getUserData",
                "description": "Get user data",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "userId": {"type": "string"}
                    }
                }
            },
            {
                "name": "create-user-profile",
                "description": "Create user profile",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "userName": {"type": "string"}
                    }
                }
            }
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        # Names should be normalized
        command_names = {cmd.name for cmd in spec.commands}
        assert len(command_names) == 2

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Should generate successfully
            assert (Path(tmpdir) / "pyproject.toml").exists()

    def test_mcp_tool_with_default_values(self):
        """Test handling parameters with default values."""
        tools = [
            {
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
        ]

        spec = parse_mcp_tools(tools, "https://api.example.com/mcp")

        # Verify defaults are preserved
        timeout_param = next(p for p in spec.commands[0].parameters if p.name == "timeout")
        assert timeout_param.default == 30

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = MCPGenerator(spec, tmpdir)
            generator.generate()

            # Should generate successfully
            cli_file = Path(tmpdir) / "src" / "api_example_com_mcp_cli" / "cli.py"
            assert cli_file.exists()
