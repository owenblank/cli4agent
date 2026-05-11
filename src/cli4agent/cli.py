"""Main CLI entry point for cli4agent.

This is the CLI generator tool that reads MCP servers or OpenAPI specs
and generates standalone Python CLI tools.
"""

import argparse
import sys
from pathlib import Path

from cli4agent.generator.mcp_generator import generate_mcp_cli
from cli4agent.generator.openapi_generator import generate_openapi_cli
from cli4agent.generator.packager import install_and_package, package_to_pyz
from cli4agent.model.spec import APISpec
from cli4agent.openapi.parser import parse_openapi_spec
from cli4agent.utils.naming import make_valid_identifier


def cmd_generate_mcp(args: argparse.Namespace) -> int:
    """Generate CLI from MCP server.

    Args:
        args: Parsed arguments

    Returns:
        Exit code
    """
    from cli4agent.mcp.client import MCPClient
    from cli4agent.mcp.parser import parse_mcp_schema

    print(f"Connecting to MCP server: {args.mcp_url}")

    # Get auth token from args or environment
    auth_token = args.auth_token
    if args.auth_type == "bearer" and not auth_token:
        import os
        auth_token = os.getenv("MCP_BEARER_TOKEN")

    try:
        # Connect to MCP server and parse schema
        with MCPClient(args.mcp_url, auth_type=args.auth_type, auth_token=auth_token, timeout=args.timeout) as client:
            spec = parse_mcp_schema(args.mcp_url, client, auth_type=args.auth_type)

        print(f"Found {len(spec.commands)} tools")

        # Generate CLI
        output_dir = Path(args.output)
        output_dir = output_dir.resolve()

        print(f"Generating CLI to: {output_dir}")
        generate_mcp_cli(spec, str(output_dir), project_name=output_dir.name)

        project_name = output_dir.name
        package_name = make_valid_identifier(project_name.replace("-", "_"))
        print(f"[OK] Generated CLI: {project_name}")
        print(f"  Location: {output_dir}")
        print()
        print("To run the generated CLI:")
        print(f"  cd {output_dir}")
        print(f"  uv run python -m {package_name} --help")

        # Package to pyz if requested
        if args.pack:
            print()
            print(f"Packaging to .pyz file...")

            try:
                pyz_path = install_and_package(output_dir, use_uv=args.use_uv)
                print(f"[OK] Created pyz: {pyz_path}")
                print()
                print(f"To run the pyz directly:")
                print(f"  {pyz_path} --help")
            except Exception as e:
                print(f"Warning: Failed to create pyz: {e}", file=sys.stderr)

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_generate_openapi(args: argparse.Namespace) -> int:
    """Generate CLI from OpenAPI spec.

    Args:
        args: Parsed arguments

    Returns:
        Exit code
    """
    spec_path = Path(args.openapi)

    if not spec_path.exists():
        print(f"Error: OpenAPI spec not found: {spec_path}", file=sys.stderr)
        return 1

    print(f"Parsing OpenAPI spec: {spec_path}")

    try:
        # Parse OpenAPI spec
        spec = parse_openapi_spec(str(spec_path))

        print(f"Found {len(spec.commands)} operations")

        # Generate CLI
        output_dir = Path(args.output)
        output_dir = output_dir.resolve()

        print(f"Generating CLI to: {output_dir}")
        generate_openapi_cli(spec, str(output_dir), project_name=output_dir.name)

        project_name = output_dir.name
        package_name = make_valid_identifier(project_name.replace("-", "_"))
        print(f"[OK] Generated CLI: {project_name}")
        print(f"  Location: {output_dir}")
        print()
        print("To run the generated CLI:")
        print(f"  cd {output_dir}")
        print(f"  uv run python -m {package_name} --help")

        # Package to pyz if requested
        if args.pack:
            print()
            print(f"Packaging to .pyz file...")

            try:
                pyz_path = install_and_package(output_dir, use_uv=args.use_uv)
                print(f"[OK] Created pyz: {pyz_path}")
                print()
                print(f"To run the pyz directly:")
                print(f"  {pyz_path} --help")
            except Exception as e:
                print(f"Warning: Failed to create pyz: {e}", file=sys.stderr)

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_package(args: argparse.Namespace) -> int:
    """Package an existing generated CLI to .pyz.

    Args:
        args: Parsed arguments

    Returns:
        Exit code
    """
    project_dir = Path(args.project)

    if not project_dir.exists():
        print(f"Error: Project directory not found: {project_dir}", file=sys.stderr)
        return 1

    print(f"Packaging project: {project_dir}")

    try:
        output_path = args.output if args.output else None
        pyz_path = install_and_package(project_dir, output_path, use_uv=args.use_uv)

        print(f"[OK] Created pyz: {pyz_path}")
        print()
        print(f"To run the pyz:")
        print(f"  {pyz_path} --help")

        return 0

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main() -> int:
    """Main entry point.

    Returns:
        Exit code
    """
    parser = argparse.ArgumentParser(
        prog="cli4agent",
        description="Generate Python CLI tools from MCP servers or OpenAPI specs",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0",
    )

    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands",
    )

    # MCP command
    parser_mcp = subparsers.add_parser(
        "from-mcp",
        help="Generate CLI from MCP server",
    )
    parser_mcp.add_argument(
        "--mcp-url",
        required=True,
        help="MCP server URL (http://, https://, or SSE endpoint)",
    )
    parser_mcp.add_argument(
        "--output",
        "-o",
        required=True,
        help="Output directory for generated CLI",
    )
    parser_mcp.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Connection timeout in seconds (default: 30)",
    )
    parser_mcp.add_argument(
        "--auth-type",
        choices=["none", "bearer", "basic", "cookie"],
        default="none",
        help="Authentication type (default: none)",
    )
    parser_mcp.add_argument(
        "--auth-token",
        help="Authentication token or credentials",
    )
    parser_mcp.add_argument(
        "--pack",
        action="store_true",
        help="Also package as .pyz file",
    )
    parser_mcp.add_argument(
        "--use-uv",
        action="store_true",
        help="Use uv for faster installation",
    )

    # OpenAPI command
    parser_openapi = subparsers.add_parser(
        "from-openapi",
        help="Generate CLI from OpenAPI spec",
    )
    parser_openapi.add_argument(
        "--openapi",
        required=True,
        help="Path to OpenAPI spec file (JSON or YAML)",
    )
    parser_openapi.add_argument(
        "--output",
        "-o",
        required=True,
        help="Output directory for generated CLI",
    )
    parser_openapi.add_argument(
        "--pack",
        action="store_true",
        help="Also package as .pyz file",
    )
    parser_openapi.add_argument(
        "--use-uv",
        action="store_true",
        help="Use uv for faster installation",
    )

    # Package command
    parser_pkg = subparsers.add_parser(
        "package",
        help="Package existing generated CLI to .pyz",
    )
    parser_pkg.add_argument(
        "project",
        help="Path to generated CLI project directory",
    )
    parser_pkg.add_argument(
        "--output",
        "-o",
        help="Output path for .pyz file (default: <project_name>.pyz)",
    )
    parser_pkg.add_argument(
        "--use-uv",
        action="store_true",
        help="Use uv for faster installation",
    )

    # Parse arguments
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 0

    # Execute command
    if args.command == "from-mcp":
        return cmd_generate_mcp(args)
    elif args.command == "from-openapi":
        return cmd_generate_openapi(args)
    elif args.command == "package":
        return cmd_package(args)
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
