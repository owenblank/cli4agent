"""CLI main module for github-cli."""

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


def cmd_get_authenticated_user(args: argparse.Namespace) -> dict:
    """Handle 'get-authenticated-user' command.

    Returns the currently authenticated user's profile information.
Requires authentication.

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
        base_url=config.get("base_url", "https://api.github.com"),
        auth_type=config.get("auth_type", "none"),
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
    )

    # Build path parameters
    path = "/user"
    # No path parameters

    # Build query parameters
    params = {}
    # No query parameters

    # Build request body
    data = None
    # No request body

    # Make request
    result = http_client.request("GET", path, params, data)
    return result

def cmd_get_user(args: argparse.Namespace) -> dict:
    """Handle 'get-user' command.

    Returns a user's profile information by username.
This endpoint does not require authentication for public users.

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
        base_url=config.get("base_url", "https://api.github.com"),
        auth_type=config.get("auth_type", "none"),
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
    )

    # Build path parameters
    path = "/users/{username}"
    path = path.replace("{username}", str(args.username))

    # Build query parameters
    params = {}
    # No query parameters

    # Build request body
    data = None
    # No request body

    # Make request
    result = http_client.request("GET", path, params, data)
    return result

def cmd_list_user_repositories(args: argparse.Namespace) -> dict:
    """Handle 'list-user-repositories' command.

    Lists public repositories for the specified user.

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
        base_url=config.get("base_url", "https://api.github.com"),
        auth_type=config.get("auth_type", "none"),
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
    )

    # Build path parameters
    path = "/users/{username}/repos"
    path = path.replace("{username}", str(args.username))

    # Build query parameters
    params = {}
    if hasattr(args, "type") and args.type is not None:
        params["type"] = args.type
    if hasattr(args, "sort") and args.sort is not None:
        params["sort"] = args.sort
    if hasattr(args, "direction") and args.direction is not None:
        params["direction"] = args.direction
    if hasattr(args, "per_page") and args.per_page is not None:
        params["per_page"] = args.per_page
    if hasattr(args, "page") and args.page is not None:
        params["page"] = args.page

    # Build request body
    data = None
    # No request body

    # Make request
    result = http_client.request("GET", path, params, data)
    return result

def cmd_get_repository(args: argparse.Namespace) -> dict:
    """Handle 'get-repository' command.

    Returns a repository's details.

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
        base_url=config.get("base_url", "https://api.github.com"),
        auth_type=config.get("auth_type", "none"),
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
    )

    # Build path parameters
    path = "/repos/{owner}/{repo}"
    path = path.replace("{owner}", str(args.owner))
    path = path.replace("{repo}", str(args.repo))

    # Build query parameters
    params = {}
    # No query parameters

    # Build request body
    data = None
    # No request body

    # Make request
    result = http_client.request("GET", path, params, data)
    return result

def cmd_create_issue(args: argparse.Namespace) -> dict:
    """Handle 'create-issue' command.

    Creates an issue in the specified repository.
Requires authentication.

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
        base_url=config.get("base_url", "https://api.github.com"),
        auth_type=config.get("auth_type", "none"),
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
    )

    # Build path parameters
    path = "/repos/{owner}/{repo}/issues"
    path = path.replace("{owner}", str(args.owner))
    path = path.replace("{repo}", str(args.repo))

    # Build query parameters
    params = {}
    # No query parameters

    # Build request body
    data = None
    # Build request body from expanded parameters
    body_args = [
            ("title", getattr(args, "title", None)),
        ("body", getattr(args, "body", None)),
        ("labels", getattr(args, "labels", None)),
        ("assignees", getattr(args, "assignees", None)),
        ]
    data = build_nested_data(body_args)
    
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

def cmd_get_issue(args: argparse.Namespace) -> dict:
    """Handle 'get-issue' command.

    Returns a single issue from the repository.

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
        base_url=config.get("base_url", "https://api.github.com"),
        auth_type=config.get("auth_type", "none"),
        auth_token=auth_token,
        timeout=config.get("timeout", 30),
    )

    # Build path parameters
    path = "/repos/{owner}/{repo}/issues/{issue_number}"
    path = path.replace("{owner}", str(args.owner))
    path = path.replace("{repo}", str(args.repo))
    path = path.replace("{issue_number}", str(args.issue_number))

    # Build query parameters
    params = {}
    # No query parameters

    # Build request body
    data = None
    # No request body

    # Make request
    result = http_client.request("GET", path, params, data)
    return result



def main() -> int:
    """Main CLI entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        prog="github-cli",
        description="Simplified GitHub REST API v3 specification for testing cli4agent CLI generator. This spec includes the most commonly used endpoints.",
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

        # Subparser for: get-authenticated-user
    parser_get_authenticated_user = subparsers.add_parser(
        "get-authenticated-user",
        help="Returns the currently authenticated user's profile information. Requires authentication.",
    )

    parser_get_authenticated_user.set_defaults(func=cmd_get_authenticated_user)
    # Subparser for: get-user
    parser_get_user = subparsers.add_parser(
        "get-user",
        help="Returns a user's profile information by username. This endpoint does not require authentication for public users.",
    )
    parser_get_user.add_argument("--username", dest='username', required=True, help='The handle for the GitHub user account')
    parser_get_user.set_defaults(func=cmd_get_user)
    # Subparser for: list-user-repositories
    parser_list_user_repositories = subparsers.add_parser(
        "list-user-repositories",
        help="Lists public repositories for the specified user.",
    )
    parser_list_user_repositories.add_argument("--username", dest='username', required=True, help='The handle for the GitHub user account')
    parser_list_user_repositories.add_argument("--type", dest='type', required=False, help='Specifies the types of repositories to return.\n', choices=['all', 'owner', 'member'])
    parser_list_user_repositories.add_argument("--sort", dest='sort', required=False, help='Specifies the sort property.\n', choices=['created', 'updated', 'pushed', 'full_name'])
    parser_list_user_repositories.add_argument("--direction", dest='direction', required=False, help='The order of sort.\n', choices=['asc', 'desc'])
    parser_list_user_repositories.add_argument("--per_page", dest='per_page', required=False, help='The number of results per page (max 100).\n')
    parser_list_user_repositories.add_argument("--page", dest='page', required=False, help='Page number of the results.\n')
    parser_list_user_repositories.set_defaults(func=cmd_list_user_repositories)
    # Subparser for: get-repository
    parser_get_repository = subparsers.add_parser(
        "get-repository",
        help="Returns a repository's details.",
    )
    parser_get_repository.add_argument("--owner", dest='owner', required=True, help='The account owner of the repository')
    parser_get_repository.add_argument("--repo", dest='repo', required=True, help='The name of the repository')
    parser_get_repository.set_defaults(func=cmd_get_repository)
    # Subparser for: create-issue
    parser_create_issue = subparsers.add_parser(
        "create-issue",
        help="Creates an issue in the specified repository. Requires authentication.",
    )
    parser_create_issue.add_argument("--owner", dest='owner', required=True, help='The account owner of the repository')
    parser_create_issue.add_argument("--repo", dest='repo', required=True, help='The name of the repository')
    parser_create_issue.add_argument("--raw-data", dest='raw_data', required=False, help='Request body as raw JSON string or file path')
    parser_create_issue.add_argument("--title", dest='title', required=True, help='Request body property: title')
    parser_create_issue.add_argument("--body", dest='body', required=False, help='Request body property: body')
    parser_create_issue.add_argument("--labels", dest='labels', action="append", help='Request body property: labels')
    parser_create_issue.add_argument("--assignees", dest='assignees', action="append", help='Request body property: assignees')
    parser_create_issue.set_defaults(func=cmd_create_issue)
    # Subparser for: get-issue
    parser_get_issue = subparsers.add_parser(
        "get-issue",
        help="Returns a single issue from the repository.",
    )
    parser_get_issue.add_argument("--owner", dest='owner', required=True, help='The account owner of the repository')
    parser_get_issue.add_argument("--repo", dest='repo', required=True, help='The name of the repository')
    parser_get_issue.add_argument("--issue_number", dest='issue_number', required=True, help='The number that identifies the issue')
    parser_get_issue.set_defaults(func=cmd_get_issue)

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
