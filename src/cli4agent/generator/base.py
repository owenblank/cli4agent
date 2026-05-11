"""Base generator class for CLI code generation.

Provides common functionality shared between MCP and OpenAPI generators.
"""

from pathlib import Path

from cli4agent.generator.templates import (
    CONFIG_TEMPLATE,
    MAIN_TEMPLATE,
    README_TEMPLATE,
    UTILS_TEMPLATE,
    PYPROJECT_TEMPLATE,
)
from cli4agent.model.spec import APISpec
from cli4agent.utils.naming import make_valid_identifier


class BaseGenerator:
    """Base class for CLI code generators."""

    def __init__(self, spec: APISpec, output_dir: str, project_name: str | None = None):
        """Initialize generator.

        Args:
            spec: APISpec from MCP or OpenAPI
            output_dir: Output directory path
            project_name: Optional project name (defaults to spec.name)
        """
        self.spec = spec
        self.output_dir = Path(output_dir)
        # Use provided project_name, or fall back to spec.name
        self.name = project_name if project_name else spec.name
        self.package_name = make_valid_identifier(self.name.replace("-", "_"))

    def _generate_pyproject(self) -> None:
        """Generate pyproject.toml."""
        # Clean up description for TOML (remove newlines, escape quotes)
        clean_description = self.spec.description.replace('\n', ' ').replace('\r', '').strip()
        if len(clean_description) > 100:
            clean_description = clean_description[:97] + "..."

        content = PYPROJECT_TEMPLATE.substitute(
            name=self.name,
            version=self.spec.version,
            description=clean_description,
            package_name=self.package_name,
            dependencies="[]",  # No external dependencies
        )
        (self.output_dir / "pyproject.toml").write_text(content, encoding="utf-8")

    def _generate_readme(self) -> None:
        """Generate README.md."""
        # Generate commands list
        commands_list = []
        for cmd in self.spec.commands:
            cmd_line = f"- `{cmd.name}`: {cmd.description or 'No description'}"
            commands_list.append(cmd_line)

        content = README_TEMPLATE.substitute(
            name=self.name,
            description=self.spec.description,
            package_name=self.package_name,
            commands_list="\n".join(commands_list),
        )
        (self.output_dir / "README.md").write_text(content, encoding="utf-8")

    def _generate_main(self, src_dir: Path) -> None:
        """Generate __main__.py."""
        content = MAIN_TEMPLATE.substitute(
            name=self.name,
            package_name=self.package_name,
        )
        (src_dir / "__main__.py").write_text(content, encoding="utf-8")

    def _generate_utils(self, src_dir: Path) -> None:
        """Generate utils.py."""
        content = UTILS_TEMPLATE.substitute(
            name=self.name,
        )
        (src_dir / "utils.py").write_text(content, encoding="utf-8")

    def _generate_config(self, src_dir: Path) -> None:
        """Generate config.py."""
        content = CONFIG_TEMPLATE.substitute(
            name=self.spec.name,
            package_name=self.package_name,
            project_folder_name=self.name,  # Use original project folder name with hyphens
            base_url=self.spec.base_url,
            auth_type=self.spec.auth_type,
        )
        (src_dir / "config.py").write_text(content, encoding="utf-8")
