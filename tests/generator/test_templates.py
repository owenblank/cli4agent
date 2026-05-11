"""Tests for code templates."""

import pytest

from cli4agent.generator.templates import (
    MCP_CLI_TEMPLATE,
    OPENAPI_CLI_TEMPLATE,
    MAIN_TEMPLATE,
    MCP_CLIENT_TEMPLATE,
    PYPROJECT_TEMPLATE,
)
from cli4agent.model.command import Command
from cli4agent.model.spec import APISpec


class TestTemplates:
    """Tests for template substitution."""

    def test_pyproject_template(self):
        """Test pyproject.toml template."""
        result = PYPROJECT_TEMPLATE.substitute(
            name="test-cli",
            version="1.0.0",
            description="Test description",
            package_name="test_cli",
            dependencies="[]",
        )
        assert 'name = "test-cli"' in result
        assert 'version = "1.0.0"' in result
        assert "test_cli.__main__:main" in result

    def test_main_template(self):
        """Test __main__.py template."""
        result = MAIN_TEMPLATE.substitute(
            name="test-cli",
            package_name="test_cli",
        )
        assert "from test_cli.cli import main" in result
        assert "if __name__ == \"__main__\"" in result

    def test_mcp_client_template(self):
        """Test MCP client template."""
        result = MCP_CLIENT_TEMPLATE.substitute(
            name="test-cli",
            server_url="https://gitmcp.io/idosal/git-mcp",
        )
        assert "class MCPClient:" in result
        assert "self.server_url = server_url" in result
        assert "https://gitmcp.io/idosal/git-mcp" in result

    def test_mcp_cli_template(self):
        """Test MCP CLI template."""
        result = MCP_CLI_TEMPLATE.substitute(
            name="test-cli",
            description="Test CLI",
            cli_name="test-cli",
            package_name="test_cli",
            server_url="https://example.com/mcp",
            auth_type="none",
            imports="from .client import MCPClient",
            commands="# commands",
            subparsers="# subparsers",
            auth_args="",
        )
        assert "def main() -> int:" in result
        assert "import argparse" in result
        assert "MCPClient" in result
        assert "server_url" in result

    def test_openapi_cli_template(self):
        """Test OpenAPI CLI template."""
        result = OPENAPI_CLI_TEMPLATE.substitute(
            name="test-cli",
            description="Test CLI",
            cli_name="test-cli",
            package_name="test_cli",
            imports="from .http_client import HTTPClient",
            commands="# commands",
            subparsers="# subparsers",
            auth_args="",
        )
        assert "def main() -> int:" in result
        assert "import argparse" in result
        assert "args.func(args)" in result
        assert "MCPClient" not in result
