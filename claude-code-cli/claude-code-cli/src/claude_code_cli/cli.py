"""CLI main module for claude-code-cli (MCP version)."""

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


def cmd_fetch_anthropics_documentation(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'fetch-anthropics-documentation' command.

    Fetch entire documentation file from GitHub repository: sse/anthropics. Useful for general questions. Always call this tool first if asked about sse/anthropics.
    """
    # Build arguments dict
    arguments = {}
    pass

    # Call tool
    result = client.call_tool("fetch_anthropics_documentation", arguments)
    return result

def cmd_search_anthropics_documentation(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'search-anthropics-documentation' command.

    Semantically search within the fetched documentation from GitHub repository: sse/anthropics. Useful for specific queries.
    """
    # Build arguments dict
    arguments = {}
    arguments["query"] = getattr(args, "query", None)

    # Call tool
    result = client.call_tool("search_anthropics_documentation", arguments)
    return result

def cmd_search_anthropics_code(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'search-anthropics-code' command.

    Search for code within the GitHub repository: "sse/anthropics" using the GitHub Search API (exact match). Returns matching files for you to query further if relevant.
    """
    # Build arguments dict
    arguments = {}
    arguments["query"] = getattr(args, "query", None)
    arguments["page"] = getattr(args, "page", None)

    # Call tool
    result = client.call_tool("search_anthropics_code", arguments)
    return result

def cmd_fetch_generic_url_content(client: MCPClient, args: argparse.Namespace) -> dict:
    """Handle 'fetch-generic-url-content' command.

    Generic tool to fetch content from any absolute URL, respecting robots.txt rules. Use this to retrieve referenced urls (absolute urls) that were mentioned in previously fetched documentation.
    """
    # Build arguments dict
    arguments = {}
    arguments["url"] = getattr(args, "url", None)

    # Call tool
    result = client.call_tool("fetch_generic_url_content", arguments)
    return result



def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        prog="claude-code-cli",
        description="GitMCP",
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

        # Subparser for: fetch-anthropics-documentation
    parser_fetch_anthropics_documentation = subparsers.add_parser(
        "fetch-anthropics-documentation",
        help="Fetch entire documentation file from GitHub repository: sse/anthropics. Useful for general questions. Always call this tool first if asked about sse/anthropics.",
    )

    parser_fetch_anthropics_documentation.set_defaults(func=cmd_fetch_anthropics_documentation)
    # Subparser for: search-anthropics-documentation
    parser_search_anthropics_documentation = subparsers.add_parser(
        "search-anthropics-documentation",
        help="Semantically search within the fetched documentation from GitHub repository: sse/anthropics. Useful for specific queries.",
    )
    parser_search_anthropics_documentation.add_argument("--query", required=True, help='The search query to find relevant documentation')
    parser_search_anthropics_documentation.set_defaults(func=cmd_search_anthropics_documentation)
    # Subparser for: search-anthropics-code
    parser_search_anthropics_code = subparsers.add_parser(
        "search-anthropics-code",
        help="Search for code within the GitHub repository: \"sse/anthropics\" using the GitHub Search API (exact match). Returns matching files for you to query further if relevant.",
    )
    parser_search_anthropics_code.add_argument("--query", required=True, help='The search query to find relevant code files')
    parser_search_anthropics_code.add_argument("--page", dest='page', required=False, help='Page number to retrieve (starting from 1). Each page contains 30 results.')
    parser_search_anthropics_code.set_defaults(func=cmd_search_anthropics_code)
    # Subparser for: fetch-generic-url-content
    parser_fetch_generic_url_content = subparsers.add_parser(
        "fetch-generic-url-content",
        help="Generic tool to fetch content from any absolute URL, respecting robots.txt rules. Use this to retrieve referenced urls (absolute urls) that were mentioned in previously fetched documentation.",
    )
    parser_fetch_generic_url_content.add_argument("--url", required=True, help='The URL of the document or page to fetch')
    parser_fetch_generic_url_content.set_defaults(func=cmd_fetch_generic_url_content)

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

    # Get custom headers from config
    custom_headers = {}
    if hasattr(config, "get"):
        custom_headers.update(config.get("custom_headers", {}))

    client = MCPClient(
        server_url=config.get("base_url", "https://gitmcp.io/sse/anthropics/claude-code"),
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
