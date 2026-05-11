"""MCP to CLI code generator.

Generates Python CLI code from MCP server schema.
"""

from pathlib import Path

from cli4agent.generator.base import BaseGenerator
from cli4agent.generator.templates import (
    MCP_CLI_TEMPLATE,
    MCP_CLIENT_TEMPLATE,
    MCP_SSE_CLIENT_TEMPLATE,
    MCP_COMMAND_TEMPLATE,
    SUBPARSER_TEMPLATE,
)
from cli4agent.model.command import Command, Parameter
from cli4agent.model.spec import APISpec
from cli4agent.utils.naming import make_function_name, make_valid_identifier
from cli4agent.utils.template_escape import escape_docstring_text, escape_help_text


class MCPGenerator(BaseGenerator):
    """Generate Python CLI code from MCP schema."""

    def generate(self) -> None:
        """Generate all CLI files.

        Creates:
        - pyproject.toml
        - README.md
        - src/<package_name>/__main__.py
        - src/<package_name>/cli.py
        - src/<package_name>/client.py
        - src/<package_name>/config.py
        - src/<package_name>/utils.py
        """
        # Create directory structure
        src_dir = self.output_dir / "src" / self.package_name
        src_dir.mkdir(parents=True, exist_ok=True)

        # Generate files
        self._generate_pyproject()
        self._generate_readme()
        self._generate_main(src_dir)
        self._generate_client(src_dir)
        self._generate_utils(src_dir)
        self._generate_config(src_dir)
        self._generate_cli(src_dir)

    def _generate_client(self, src_dir: Path) -> None:
        """Generate client.py."""
        # Choose template based on transport type
        if self._is_sse_server():
            template = MCP_SSE_CLIENT_TEMPLATE
        else:
            template = MCP_CLIENT_TEMPLATE

        content = template.substitute(
            name=self.name,
            server_url=self.spec.base_url,
        )
        (src_dir / "client.py").write_text(content, encoding="utf-8")

    def _generate_cli(self, src_dir: Path) -> None:
        """Generate cli.py with all commands."""
        # Generate imports
        imports = [
            "from .client import MCPClient, MCPClientError",
            "from .config import load_config",
        ]

        # Generate command functions
        commands = []
        subparsers = []

        for cmd in self.spec.commands:
            func_name = make_function_name(cmd.name)
            cmd_func = self._generate_command_function(cmd, func_name)
            subparser = self._generate_subparser(cmd, func_name)

            commands.append(cmd_func)
            subparsers.append(subparser)

        # Combine all parts
        content = MCP_CLI_TEMPLATE.substitute(
            name=self.name,
            description=escape_help_text(self.spec.description),
            cli_name=self.name,
            package_name=self.package_name,
            server_url=self.spec.base_url,
            auth_type=self.spec.auth_type,
            imports="\n".join(imports),
            commands="\n".join(commands),
            subparsers="\n".join(subparsers),
            auth_args=self._generate_auth_args(),
        )

        (src_dir / "cli.py").write_text(content, encoding="utf-8")

    def _is_sse_server(self) -> bool:
        """Check if the MCP server uses SSE transport.

        Returns:
            True if server URL indicates SSE transport
        """
        return (
            "/sse" in self.spec.base_url or
            self.spec.base_url.endswith("/sse") or
            "gitmcp.io" in self.spec.base_url
        )

    def _generate_command_function(self, cmd: Command, func_name: str) -> str:
        """Generate a command function.

        Args:
            cmd: Command to generate
            func_name: Function name (snake_case)

        Returns:
            Function code
        """
        # Generate argument parsing code
        arg_parsing = []
        for param in cmd.parameters:
            if param.param_type == "body":
                continue  # Skip body parameter

            var_name = make_valid_identifier(param.name)
            if param.type == "bool":
                arg_parsing.append(f'arguments["{param.name}"] = getattr(args, "{var_name}", False)')
            elif param.type == "list":
                arg_parsing_list = f'arguments["{param.name}"] = getattr(args, "{var_name}", [])'
                arg_parsing.append(arg_parsing_list)
            else:
                arg_parsing.append(
                    f'arguments["{param.name}"] = getattr(args, "{var_name}", None)'
                )

        # Handle data/body argument
        if cmd.has_body:
            arg_parsing.append('if hasattr(args, "data") and args.data:')
            arg_parsing_body = '    arguments = parse_json_arg(args.data)'
            arg_parsing.append(arg_parsing_body)

        arg_parsing_code = "\n    ".join(arg_parsing) if arg_parsing else "pass"

        return MCP_COMMAND_TEMPLATE.substitute(
            function_name=func_name,
            command_name=cmd.name,
            description=escape_docstring_text(cmd.description or "No description"),
            tool_name=cmd.tool_name or cmd.name,
            arg_parsing=arg_parsing_code,
        )

    def _generate_subparser(self, cmd: Command, func_name: str) -> str:
        """Generate a subparser definition.

        Args:
            cmd: Command to generate
            func_name: Function name

        Returns:
            Subparser code
        """
        # Generate argument definitions
        arg_definitions = []

        for param in cmd.parameters:
            var_name = make_valid_identifier(param.name)
            flag_name = f"--{param.name}"

            # Build argparse add_argument call
            args_parts = [f'"{flag_name}"']

            if not param.required and param.type != "bool":
                args_parts.append(f"dest={var_name!r}")

            if param.type == "bool":
                args_parts.append('action="store_true"')
            elif param.type == "list":
                args_parts.append('action="append"')
            else:
                if not param.required:
                    args_parts.append(f"required=False")
                else:
                    args_parts.append("required=True")

            if param.description:
                args_parts.append(f"help={param.description!r}")

            if param.enum:
                enum_str = ",".join(str(e) for e in param.enum)
                args_parts.append(f'choices=["{enum_str}"]')

            arg_line = f"    parser_{func_name}.add_argument({', '.join(args_parts)})"
            arg_definitions.append(arg_line)

        arg_definitions_code = "\n".join(arg_definitions)

        # Escape description for use in Python string
        desc = cmd.description or "No description"
        escaped_desc = escape_help_text(desc)

        return SUBPARSER_TEMPLATE.substitute(
            command_name=cmd.name,
            function_name=func_name,
            description=escaped_desc,
            arg_definitions=arg_definitions_code,
        )

    def _generate_auth_args(self) -> str:
        """Generate authentication argument definitions.

        Returns:
            Authentication argument code
        """
        if self.spec.auth_type == "none":
            return ""

        auth_args = []
        if self.spec.auth_type == "cookie":
            # Add both --session-id and --auth-token for cookie auth
            auth_args.append('parser.add_argument("--session-id", help="Session ID for cookie authentication")')
            auth_args.append('parser.add_argument("--auth-token", help="Authentication token (alternative to --session-id)")')
        else:
            # Default for bearer, basic, apikey, etc.
            auth_args.append('parser.add_argument("--auth-token", help="Authentication token")')

        return "\n    ".join(auth_args)


def generate_mcp_cli(spec: APISpec, output_dir: str, project_name: str | None = None) -> None:
    """Generate Python CLI from MCP schema.

    Args:
        spec: APISpec from MCP server
        output_dir: Output directory path
        project_name: Optional project name (defaults to output_dir basename)
    """
    generator = MCPGenerator(spec, output_dir, project_name)
    generator.generate()
