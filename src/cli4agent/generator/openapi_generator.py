"""OpenAPI to CLI code generator.

Generates Python CLI code from OpenAPI schema.
"""

from pathlib import Path

from cli4agent.generator.base import BaseGenerator
from cli4agent.generator.templates import (
    OPENAPI_CLI_TEMPLATE,
    HTTP_CLIENT_TEMPLATE,
    OPENAPI_COMMAND_TEMPLATE,
    SUBPARSER_TEMPLATE,
)
from cli4agent.model.command import Command, Parameter
from cli4agent.model.spec import APISpec
from cli4agent.utils.naming import make_function_name, make_valid_identifier
from cli4agent.utils.template_escape import escape_docstring_text, escape_help_text


class OpenAPIGenerator(BaseGenerator):
    """Generate Python CLI code from OpenAPI schema."""

    def generate(self) -> None:
        """Generate all CLI files.

        Creates:
        - pyproject.toml
        - README.md
        - src/<package_name>/__main__.py
        - src/<package_name>/cli.py
        - src/<package_name>/http_client.py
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
        self._generate_http_client(src_dir)
        self._generate_utils(src_dir)
        self._generate_config(src_dir)
        self._generate_cli(src_dir)

    def _generate_http_client(self, src_dir: Path) -> None:
        """Generate http_client.py."""
        content = HTTP_CLIENT_TEMPLATE.substitute(
            name=self.name,
            auth_name=self.spec.auth_name,
        )
        (src_dir / "http_client.py").write_text(content, encoding="utf-8")

    def _generate_cli(self, src_dir: Path) -> None:
        """Generate cli.py with all commands."""
        # Generate imports
        imports = [
            "import urllib.parse",
            "from .http_client import HTTPClient, HTTPClientError",
            "from .config import load_config",
            "from .utils import parse_json_arg, parse_list_arg, build_nested_data",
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
        content = OPENAPI_CLI_TEMPLATE.substitute(
            name=self.name,
            description=escape_help_text(self.spec.description),
            cli_name=self.name,
            package_name=self.package_name,
            imports="\n".join(imports),
            commands="\n".join(commands),
            subparsers="\n".join(subparsers),
            auth_args=self._generate_auth_args(),
        )

        (src_dir / "cli.py").write_text(content, encoding="utf-8")

    def _generate_command_function(self, cmd: Command, func_name: str) -> str:
        """Generate a command function.

        Args:
            cmd: Command to generate
            func_name: Function name (snake_case)

        Returns:
            Function code
        """
        # Generate path parameters
        path_params = []
        for param in cmd.get_path_params():
            var_name = make_valid_identifier(param.name)
            # All path parameters now use named arguments (--param-name)
            path_params.append(
                f'path = path.replace("{{{param.name}}}", str(args.{var_name}))'
            )

        path_params_code = "\n    ".join(path_params) if path_params else "# No path parameters"

        # Generate query parameters
        query_params = []
        for param in cmd.get_query_params():
            var_name = make_valid_identifier(param.name)
            if param.required:
                query_params.append(f'if args.{var_name} is not None:')
                query_params.append(f'    params["{param.name}"] = args.{var_name}')
            else:
                query_params.append(f'if hasattr(args, "{var_name}") and args.{var_name} is not None:')
                query_params.append(f'    params["{param.name}"] = args.{var_name}')

        query_params_code = "\n    ".join(query_params) if query_params else "# No query parameters"

        # Generate body parameters
        body_params = []
        if cmd.has_body:
            # Check if there are expanded body parameters
            expanded_body_params = [p for p in cmd.parameters if p.param_type == "body" and p.json_path]
            has_expanded = len(expanded_body_params) > 0

            if has_expanded:
                # Generate code for expanded body parameters
                body_collect_lines = []
                for param in expanded_body_params:
                    var_name = make_valid_identifier(param.name)
                    json_path = param.json_path or param.name
                    body_collect_lines.append(f'("{json_path}", getattr(args, "{var_name}", None))')

                body_collect_code = ",\n        ".join(body_collect_lines)

                body_params.append("# Build request body from expanded parameters")
                body_params.append("body_args = [")
                body_params.append(f"        {body_collect_code},")
                body_params.append("    ]")
                body_params.append("data = build_nested_data(body_args)")
            else:
                # Legacy code for non-expanded body parameters
                body_params.append('# No expanded body parameters')

            # Add raw-data parameter support
            body_params.append("")
            body_params.append("# Check for --raw-data parameter")
            body_params.append('if hasattr(args, "raw_data") and args.raw_data is not None:')
            body_params.append("    try:")
            body_params.append("        raw_data = parse_json_arg(args.raw_data)")
            body_params.append("        if data is None:")
            body_params.append("            data = raw_data")
            body_params.append("        else:")
            body_params.append("            # Merge: expanded params take precedence")
            body_params.append("            data = {**raw_data, **data}")
            body_params.append("    except Exception as e:")
            body_params.append(f'        raise ValueError(f"Invalid JSON for --raw-data: {{e}}")')

        body_params_code = "\n    ".join(body_params) if body_params else "# No request body"

        return OPENAPI_COMMAND_TEMPLATE.substitute(
            function_name=func_name,
            command_name=cmd.name,
            description=escape_docstring_text(cmd.description or "No description"),
            path=cmd.path or "",
            method=cmd.method or "GET",
            path_params=path_params_code,
            query_params=query_params_code,
            body_params=body_params_code,
            base_url=self.spec.base_url,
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
            # All parameters now use named arguments (--flag-name)
            flag_name = f"--{param.name}"

            # Build argparse add_argument call
            args_parts = [f'"{flag_name}"']

            # Add dest for non-bool parameters (use var_name, not param.name)
            if param.type != "bool":
                args_parts.append(f"dest={var_name!r}")

            if param.type == "bool":
                args_parts.append('action="store_true"')
                if param.description:
                    args_parts.append(f"help={param.description!r}")
            elif param.is_array:
                # Array parameters use append action
                args_parts.append('action="append"')
                if param.required:
                    args_parts.append("required=True")
                if param.description:
                    args_parts.append(f"help={param.description!r}")
            else:
                if param.required:
                    args_parts.append("required=True")
                else:
                    args_parts.append(f"required=False")

                if param.description:
                    args_parts.append(f"help={param.description!r}")

            if param.enum:
                enum_values = ", ".join(repr(str(e)) for e in param.enum)
                args_parts.append(f"choices=[{enum_values}]")

            arg_line = f"    parser_{func_name}.add_argument({', '.join(args_parts)})"
            arg_definitions.append(arg_line)

        arg_definitions_code = "\n".join(arg_definitions)

        # Escape description for use in help parameter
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
        if self.spec.auth_type in ["bearer", "basic"]:
            auth_args.append('parser.add_argument("--auth-token", help="Authentication token")')
        elif self.spec.auth_type == "apikey":
            auth_args.append(f'parser.add_argument("--api-key", help="API key")')
        elif self.spec.auth_type == "cookie":
            # Add both --session-id and --auth-token for cookie auth
            auth_args.append('parser.add_argument("--session-id", help="Session ID for cookie authentication")')
            auth_args.append('parser.add_argument("--auth-token", help="Authentication token (alternative to --session-id)")')

        return "\n    ".join(auth_args)


def generate_openapi_cli(spec: APISpec, output_dir: str, project_name: str | None = None) -> None:
    """Generate Python CLI from OpenAPI schema.

    Args:
        spec: APISpec from OpenAPI
        output_dir: Output directory path
        project_name: Optional project name (defaults to output_dir basename)
    """
    generator = OpenAPIGenerator(spec, output_dir, project_name)
    generator.generate()
