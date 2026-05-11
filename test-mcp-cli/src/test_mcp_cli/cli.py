"""CLI main module for test-mcp-cli (MCP version)."""

import argparse
import json
import sys
from typing import Any

from .client import MCPClient, MCPClientError
from .config import load_config


def format_output(data: Any, output_format: str = "json") -> str:
    """Format output data.

    Args:
        data: Data to format
        output_format: Output format (json, pretty)

    Returns:
        Formatted string
    """
    if output_format == "json":
        return json.dumps(data, indent=None)
    elif output_format == "pretty":
        return json.dumps(data, indent=2)
    else:
        return str(data)


def cmd_test_add(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'test-add' command.

    Add two numbers
    """
    # Build arguments dict
    arguments = {}
    arguments["a"] = getattr(args, "a", None)
    arguments["b"] = getattr(args, "b", None)

    # Call tool
    result = client.call_tool("test_add", arguments)
    return result

def cmd_test_echo(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'test-echo' command.

    Echo input text
    """
    # Build arguments dict
    arguments = {}
    arguments["text"] = getattr(args, "text", None)

    # Call tool
    result = client.call_tool("test_echo", arguments)
    return result

def cmd_test_greet(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'test-greet' command.

    Greet a person by name
    """
    # Build arguments dict
    arguments = {}
    arguments["name"] = getattr(args, "name", None)

    # Call tool
    result = client.call_tool("test_greet", arguments)
    return result



def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        prog="test-mcp-cli",
        description="Test MCP Server",
    )
    parser.add_argument(
        "--output",
        "-o",
        choices=["json", "pretty"],
        default="json",
        help="Output format (default: json)",
    )
    

    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
    )

        # Subparser for: test-add
    parser_test_add = subparsers.add_parser(
        "test-add",
        help="Add two numbers",
    )
    parser_test_add.add_argument("--a", required=True, help='First number')
    parser_test_add.add_argument("--b", required=True, help='Second number')
    parser_test_add.set_defaults(func=cmd_test_add)
    # Subparser for: test-echo
    parser_test_echo = subparsers.add_parser(
        "test-echo",
        help="Echo input text",
    )
    parser_test_echo.add_argument("--text", required=True, help='Text to echo')
    parser_test_echo.set_defaults(func=cmd_test_echo)
    # Subparser for: test-greet
    parser_test_greet = subparsers.add_parser(
        "test-greet",
        help="Greet a person by name",
    )
    parser_test_greet.add_argument("--name", required=True, help='Person name')
    parser_test_greet.set_defaults(func=cmd_test_greet)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Initialize MCP client
    # Load configuration
    config = load_config()

    # Get auth token from command line args or config
    auth_token = None
    if hasattr(args, "auth_token") and args.auth_token is not None:
        auth_token = args.auth_token
    elif hasattr(args, "session_id") and args.session_id is not None:
        auth_token = args.session_id
    else:
        auth_token = config.get("auth_token")

    auth_type = config.get("auth_type", "none")

    client = MCPClient(
        server_url=config.get("base_url", "http://localhost:8767"),
        auth_type=auth_type,
        auth_token=auth_token,
        timeout=config.get("timeout", 30)
    )

    # Execute command
    try:
        # Bind client to command function
        import functools
        func = functools.partial(args.func, client)
        result = func(args)
        if result is not None:
            print(format_output(result, args.output))
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    finally:
        client.close()


if __name__ == "__main__":
    sys.exit(main())
