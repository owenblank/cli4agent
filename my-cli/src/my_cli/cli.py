"""CLI main module for my-cli."""

import argparse
import json
import sys
from typing import Any

import urllib.parse
from .http_client import HTTPClient, HTTPClientError
from .config import load_config
from .utils import parse_json_arg, parse_list_arg, build_nested_data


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


def cmd_create_chat_completion(args: argparse.Namespace) -> dict:
    """Handle 'create-chat-completion' command.

    对接大模型 AI 对话，兼容 OpenAI API 格式
    """
    # Initialize HTTP client
    config = load_config()

    # Command line args override config for authentication
    auth_token = config.get("auth_token")
    if hasattr(args, "auth_token") and args.auth_token is not None:
        auth_token = args.auth_token
    if hasattr(args, "api_key") and args.api_key is not None:
        auth_token = args.api_key

    http_client = HTTPClient(
        base_url=config.get("base_url", "https://dashscope.aliyuncs.com/compatible-mode/v1"),
        auth_type=config.get("auth_type", "none"),
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
    )

    # Build path parameters
    path = "/chat/completions"
    # No path parameters

    # Build query parameters
    params = {}
    # No query parameters

    # Build request body
    data = None
    # No expanded body parameters
    
    # Check for --raw-data parameter
    if hasattr(args, "raw_data") and args.raw_data is not None:
        try:
            raw_data = parse_json_arg(args.raw_data)
            if data is None:
                data = raw_data
            else:
                # Merge: expanded params take precedence
                data = {**raw_data, **data}
        except Exception as e:
            raise ValueError(f"Invalid JSON for --raw-data: {e}")

    # Make request
    result = http_client.request("POST", path, params, data)
    return result



def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        prog="my-cli",
        description="基于 OpenAI API 格式 + Petstore 规范风格",
    )
    parser.add_argument(
        "--output",
        "-o",
        choices=["json", "pretty"],
        default="json",
        help="Output format (default: json)",
    )
    parser.add_argument("--auth-token", help="Authentication token")

    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
    )

        # Subparser for: create-chat-completion
    parser_create_chat_completion = subparsers.add_parser(
        "create-chat-completion",
        help="对接大模型 AI 对话，兼容 OpenAI API 格式",
    )
    parser_create_chat_completion.add_argument("--raw-data", dest='raw_data', required=False, help='Request body as raw JSON string or file path')
    parser_create_chat_completion.set_defaults(func=cmd_create_chat_completion)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Execute command
    try:
        result = args.func(args)
        if result is not None:
            print(format_output(result, args.output))
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
