"""API specification model for cli4agent."""

from dataclasses import dataclass, field
from typing import Any

from cli4agent.model.command import Command


@dataclass
class APISpec:
    """Unified API specification model.

    This model represents a normalized API specification that can come from
    either MCP (Model Context Protocol) or OpenAPI.

    Attributes:
        name: API/CLI name (e.g., "petstore-cli", "weather-mcp")
        description: API description
        version: API version
        base_url: Base URL for API (MCP server URL or OpenAPI server URL)
        source_type: Source type ("mcp" or "openapi")
        commands: List of commands
        auth_type: Authentication type (none, bearer, basic, apikey)
        auth_location: Where auth token goes (header, query)
        auth_name: Auth parameter name (e.g., "Authorization", "api_key")
        metadata: Additional metadata from source
    """

    name: str
    description: str
    base_url: str
    source_type: str  # "mcp" or "openapi"
    commands: list[Command] = field(default_factory=list)
    version: str = "1.0.0"
    auth_type: str = "none"  # none, bearer, basic, apikey, cookie
    auth_location: str = "header"  # header, query
    auth_name: str = "Authorization"
    metadata: dict[str, Any] = field(default_factory=dict)

    def get_commands_by_group(self, group: str) -> list[Command]:
        """Get all commands in a specific group."""
        return [c for c in self.commands if c.group == group]

    def get_groups(self) -> list[str]:
        """Get all unique command groups."""
        groups = {c.group for c in self.commands if c.group}
        return sorted(groups)

    def get_command(self, name: str) -> Command | None:
        """Get a command by name."""
        for cmd in self.commands:
            if cmd.name == name:
                return cmd
        return None
