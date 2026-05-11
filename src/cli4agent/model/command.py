"""Command model for cli4agent."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Parameter:
    """Represents a parameter in a command.

    Attributes:
        name: Parameter name
        description: Parameter description
        type: Python type (e.g., "str", "int", "bool")
        json_type: Original JSON schema type
        required: Whether the parameter is required
        default: Default value (if any)
        param_type: Where the parameter goes (path, query, header, body)
        format: Format hint (e.g., "date-time", "uuid")
        json_path: JSON path for nested properties (e.g., "user.name")
        parent_param: Parent parameter name for nested properties
        is_array: Whether this is an array parameter (for append action)
    """

    name: str
    type: str
    json_type: str
    required: bool = False
    default: Any = None
    description: str = ""
    param_type: str = "query"  # path, query, header, body
    format: str | None = None
    enum: list[Any] | None = None
    json_path: str | None = None  # For expanded nested properties
    parent_param: str | None = None  # Parent parameter name
    is_array: bool = False  # Array parameter uses append action


@dataclass
class Command:
    """Represents a CLI command.

    Attributes:
        name: Command name in kebab-case (e.g., "get-user")
        description: Command description
        group: Command group/category (e.g., "users", "pets")
        original_name: Original name from schema (before conversion)
        parameters: List of parameters
        has_body: Whether the command has a request body
        body_type: Python type for request body (if any)
        response_type: Python type for response
        method: HTTP method for OpenAPI commands
        path: URL path for OpenAPI commands
        tool_name: Original tool name for MCP commands
    """

    name: str
    description: str
    parameters: list[Parameter] = field(default_factory=list)
    group: str | None = None
    original_name: str = ""
    has_body: bool = False
    body_type: str | None = None
    response_type: str = "dict"  # Default to dict
    method: str | None = None  # GET, POST, etc. for OpenAPI
    path: str | None = None  # URL path for OpenAPI
    tool_name: str | None = None  # Original tool name for MCP

    def get_required_params(self) -> list[Parameter]:
        """Get required parameters."""
        return [p for p in self.parameters if p.required]

    def get_optional_params(self) -> list[Parameter]:
        """Get optional parameters."""
        return [p for p in self.parameters if not p.required]

    def get_path_params(self) -> list[Parameter]:
        """Get path parameters."""
        return [p for p in self.parameters if p.param_type == "path"]

    def get_query_params(self) -> list[Parameter]:
        """Get query parameters."""
        return [p for p in self.parameters if p.param_type == "query"]

    def get_header_params(self) -> list[Parameter]:
        """Get header parameters."""
        return [p for p in self.parameters if p.param_type == "header"]
