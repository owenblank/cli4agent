"""CLI main module for test-cli-hyphen (MCP version)."""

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


def cmd_calculate(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'calculate' command.

    Perform mathematical calculations
    """
    # Build arguments dict
    arguments = {}
    arguments["expression"] = getattr(args, "expression", None)

    # Call tool
    result = client.call_tool("calculate", arguments)
    return result

def cmd_reverse_text(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'reverse-text' command.

    Reverse a string of text
    """
    # Build arguments dict
    arguments = {}
    arguments["text"] = getattr(args, "text", None)

    # Call tool
    result = client.call_tool("reverse_text", arguments)
    return result

def cmd_get_current_time(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'get-current-time' command.

    Get current server time
    """
    # Build arguments dict
    arguments = {}
    arguments["format"] = getattr(args, "format", None)

    # Call tool
    result = client.call_tool("get_current_time", arguments)
    return result

def cmd_echo_json(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'echo-json' command.

    Echo back the input as JSON
    """
    # Build arguments dict
    arguments = {}
    arguments["data"] = getattr(args, "data", None)
    arguments["repeat"] = getattr(args, "repeat", None)

    # Call tool
    result = client.call_tool("echo_json", arguments)
    return result



def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        prog="test-cli-hyphen",
        description="Local Test MCP Server",
    )
    parser.add_argument(
        "--output",
        "-o",
        choices=["json", "pretty"],
        default="json",
        help="Output format (default: json)",
    )
    parser.add_argument("--session-id", help="Session ID for cookie authentication")
    parser.add_argument("--auth-token", help="Authentication token (alternative to --session-id)")

    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
    )

        # Subparser for: calculate
    parser_calculate = subparsers.add_parser(
        "calculate",
        help="Perform mathematical calculations",
    )
    parser_calculate.add_argument("--expression", required=True, help='Mathematical expression to evaluate (e.g., "2 + 3", "10 * 5")')
    parser_calculate.set_defaults(func=cmd_calculate)
    # Subparser for: reverse-text
    parser_reverse_text = subparsers.add_parser(
        "reverse-text",
        help="Reverse a string of text",
    )
    parser_reverse_text.add_argument("--text", required=True, help='Text to reverse')
    parser_reverse_text.set_defaults(func=cmd_reverse_text)
    # Subparser for: get-current-time
    parser_get_current_time = subparsers.add_parser(
        "get-current-time",
        help="Get current server time",
    )
    parser_get_current_time.add_argument("--format", dest='format', required=False, help='Time format (iso, readable, timestamp)', choices=["iso,readable,timestamp"])
    parser_get_current_time.set_defaults(func=cmd_get_current_time)
    # Subparser for: echo-json
    parser_echo_json = subparsers.add_parser(
        "echo-json",
        help="Echo back the input as JSON",
    )
    parser_echo_json.add_argument("--data", required=True, help='Data to echo back')
    parser_echo_json.add_argument("--repeat", dest='repeat', required=False, help='Number of times to repeat')
    parser_echo_json.set_defaults(func=cmd_echo_json)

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

    auth_type = config.get("auth_type", "cookie")

    # Get custom headers from config
    custom_headers = {}
    if hasattr(config, "get"):
        custom_headers.update(config.get("custom_headers", {}))

    client = MCPClient(
        server_url=config.get("base_url", "http://localhost:9876"),
        auth_type=auth_type,
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
        custom_headers=custom_headers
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
