"""MCP schema parser.

Parses MCP tool definitions into the unified APISpec model.
"""

from typing import Any

from cli4agent.model.command import Command, Parameter
from cli4agent.model.spec import APISpec
from cli4agent.mcp.client import MCPClient
from cli4agent.utils.naming import make_command_name, make_function_name
from cli4agent.utils.types import get_python_type, is_optional_type


def parse_json_schema_type(schema: dict[str, Any]) -> tuple[str, bool]:
    """Parse JSON Schema type definition.

    Args:
        schema: JSON Schema definition

    Returns:
        Tuple of (python_type, is_optional)
    """
    json_type = schema.get("type", "string")

    # Handle array of types
    if isinstance(json_type, list):
        # Find first non-null type
        for t in json_type:
            if t != "null":
                return get_python_type(t), True
        return "str", True

    # Single type
    python_type = get_python_type(json_type, schema.get("format"))
    is_optional = is_optional_type(schema) or schema.get("nullable", False)

    return python_type, is_optional


def parse_tool_property(
    name: str,
    prop_schema: dict[str, Any],
    required: bool = False,
) -> Parameter:
    """Parse a tool property into a Parameter.

    Args:
        name: Property name
        prop_schema: JSON Schema for the property
        required: Whether the property is required

    Returns:
        Parameter object
    """
    python_type, is_optional = parse_json_schema_type(prop_schema)

    return Parameter(
        name=name,
        type=python_type,
        json_type=prop_schema.get("type", "string"),
        required=required and not is_optional,
        default=prop_schema.get("default"),
        description=prop_schema.get("description", ""),
        param_type="query",  # MCP tools use query-like params
        format=prop_schema.get("format"),
        enum=prop_schema.get("enum"),
    )


def parse_tool(tool_def: dict[str, Any]) -> Command:
    """Parse an MCP tool definition into a Command.

    Args:
        tool_def: Tool definition from MCP server

    Returns:
        Command object
    """
    name = tool_def.get("name", "")
    description = tool_def.get("description", "")
    input_schema = tool_def.get("inputSchema", {})

    # Parse parameters from input schema
    parameters = []
    required_fields = set(input_schema.get("required", []))
    properties = input_schema.get("properties", {})

    for prop_name, prop_schema in properties.items():
        is_required = prop_name in required_fields
        param = parse_tool_property(prop_name, prop_schema, is_required)
        parameters.append(param)

    # Create command
    command_name = make_command_name(name)

    return Command(
        name=command_name,
        description=description,
        parameters=parameters,
        original_name=name,
        tool_name=name,
        has_body=False,  # MCP tools don't have request bodies
        response_type="dict",  # Most tools return dict
    )


def parse_mcp_schema(
    server_url: str,
    client: MCPClient | None = None,
    auth_type: str = "none",
) -> APISpec:
    """Parse MCP server schema into APISpec.

    Args:
        server_url: MCP server URL
        client: Optional MCPClient instance (will create if not provided)
        auth_type: Authentication type (none, bearer, basic, cookie)

    Returns:
        APISpec object
    """
    # Create client if not provided
    close_client = False
    if client is None:
        client = MCPClient(server_url, auth_type=auth_type)
        close_client = True

    try:
        # Initialize connection
        server_info = client.initialize()

        # List tools
        tools = client.list_tools()

        # Parse tools into commands
        commands = [parse_tool(tool) for tool in tools]

        # Generate CLI name from server URL
        # e.g., "https://example.com/mcp" -> "example-mcp-cli"
        import urllib.parse
        from cli4agent.utils.naming import make_valid_identifier

        parsed = urllib.parse.urlparse(server_url)
        hostname = parsed.hostname or "unknown"
        cli_name = make_valid_identifier(hostname.replace(".", "-")) + "-mcp-cli"

        return APISpec(
            name=cli_name,
            description=server_info.get("serverInfo", {}).get(
                "name", "MCP Server CLI"
            ),
            version="1.0.0",
            base_url=server_url,
            source_type="mcp",
            auth_type=auth_type,
            commands=commands,
            metadata={
                "serverInfo": server_info,
                "capabilities": server_info.get("capabilities", {}),
            },
        )
    finally:
        if close_client:
            client.close()


def parse_mcp_tools(tools: list[dict[str, Any]], base_url: str) -> APISpec:
    """Parse MCP tools directly (without connecting to server).

    Args:
        tools: List of tool definitions
        base_url: MCP server URL

    Returns:
        APISpec object
    """
    commands = [parse_tool(tool) for tool in tools]

    # Generate CLI name
    import urllib.parse
    from cli4agent.utils.naming import make_valid_identifier

    parsed = urllib.parse.urlparse(base_url)
    hostname = parsed.hostname or "unknown"
    cli_name = make_valid_identifier(hostname.replace(".", "-")) + "-mcp-cli"

    return APISpec(
        name=cli_name,
        description="MCP Server CLI",
        version="1.0.0",
        base_url=base_url,
        source_type="mcp",
        commands=commands,
    )
