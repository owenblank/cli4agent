"""PYZ packager for generated CLI tools.

Packages generated Python projects into standalone .pyz files
using the standard library zipapp module.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import tomllib

from cli4agent.exceptions import PackagerError
from cli4agent.model.spec import APISpec


def find_dependencies(project_dir: Path) -> list[str]:
    """Find all dependencies required by the generated project.

    This function properly parses pyproject.toml to extract dependencies,
    handling both simple lists and complex dependency specifications.

    If pyproject.toml doesn't exist or has no dependencies listed,
    it falls back to scanning generated code for common dependencies.

    Args:
        project_dir: Path to generated project directory

    Returns:
        List of dependency names (without version specifiers)
    """
    # Read pyproject.toml
    pyproject_path = project_dir / "pyproject.toml"

    if not pyproject_path.exists():
        return []

    try:
        # Parse pyproject.toml using tomllib (Python 3.11+)
        with open(pyproject_path, "rb") as f:
            pyproject = tomllib.load(f)

        # Extract dependencies from [project.dependencies]
        dependencies = []
        project_section = pyproject.get("project", {})
        deps_list = project_section.get("dependencies", [])

        for dep in deps_list:
            # Extract package name from dependency specification
            # e.g., "websockets>=12.0" -> "websockets"
            # e.g., "package[extra]>=1.0" -> "package"
            dep = dep.strip()

            # Split by common separators
            for separator in [">=", "<=", "==", "!=", "~=", ">", "<", ";"]:
                if separator in dep:
                    dep = dep.split(separator)[0].strip()
                    break

            # Remove any extras like package[extra1,extra2]
            if "[" in dep:
                dep = dep.split("[")[0]

            dependencies.append(dep)

        # If no dependencies found in pyproject.toml, scan code for runtime dependencies
        # This handles cases where generated CLI tools use websockets but don't
        # declare it in pyproject.toml (for zero-dependency design)
        if not dependencies:
            return _find_dependencies_fallback(project_dir)

        return dependencies

    except Exception as e:
        # Fall back to simple string matching if TOML parsing fails
        print(f"Warning: Failed to parse pyproject.toml: {e}")
        return _find_dependencies_fallback(project_dir)


def _find_dependencies_fallback(project_dir: Path) -> list[str]:
    """Fallback method to find dependencies by scanning generated code.

    Args:
        project_dir: Path to generated project directory

    Returns:
        List of dependency names
    """
    dependencies = []

    # Read the client.py to check if it uses websockets
    for client_path in project_dir.glob("src/*/client.py"):
        try:
            content = client_path.read_text(encoding="utf-8")
            if "import websockets" in content or "websockets" in content:
                dependencies.append("websockets")
        except Exception:
            pass

    return dependencies


def copy_dependency_to_pyz(pyz_path: Path, dependency_name: str) -> None:
    """Copy a dependency package into the pyz file.

    Args:
        pyz_path: Path to the .pyz file
        dependency_name: Name of the dependency package
    """
    # Import the dependency to find its location
    try:
        import importlib.util

        spec = importlib.util.find_spec(dependency_name)
        if spec is None or spec.origin is None:
            print(f"Warning: Could not find dependency: {dependency_name}")
            return

        # Get the package directory
        if spec.submodule_search_locations:
            # It's a package
            package_dir = Path(spec.submodule_search_locations[0])
        else:
            # It's a single module
            package_dir = Path(spec.origin).parent

        # Open the pyz file
        with zipfile.ZipFile(pyz_path, "a") as zf:
            # Add all Python files from the package
            for file_path in package_dir.rglob("*.py"):
                if "__pycache__" in str(file_path):
                    continue

                arcname = file_path.relative_to(package_dir.parent)
                zf.write(file_path, arcname)

    except Exception as e:
        print(f"Warning: Failed to copy dependency {dependency_name}: {e}")


def package_to_pyz(
    project_dir: str | Path,
    output_path: str | Path | None = None,
    include_deps: bool = True,
) -> Path:
    """Package a generated Python project into a .pyz file.

    Args:
        project_dir: Path to generated project directory
        output_path: Output path for .pyz file (default: <project_name>.pyz)
        include_deps: Whether to include third-party dependencies

    Returns:
        Path to generated .pyz file

    Raises:
        PackagerError: If packaging fails
    """
    project_dir = Path(project_dir).resolve()

    if not project_dir.exists():
        raise PackagerError(f"Project directory not found: {project_dir}")

    # Read pyproject.toml to get project name
    pyproject_path = project_dir / "pyproject.toml"
    if not pyproject_path.exists():
        raise PackagerError(f"pyproject.toml not found in: {project_dir}")

    # Extract project name from pyproject.toml
    try:
        with open(pyproject_path, "rb") as f:
            pyproject = tomllib.load(f)
            # Try to get name from [project] section first, then from top level
            project_name = pyproject.get("project", {}).get("name")
            if not project_name:
                project_name = pyproject.get("name", project_dir.name)
    except Exception:
        # Fallback to simple parsing if tomllib fails
        project_name = None
        # Try multiple encodings
        for encoding in ["utf-8", "gbk", "gb2312", "latin-1"]:
            try:
                with open(pyproject_path, "r", encoding=encoding) as f:
                    for line in f:
                        if line.startswith("name ="):
                            project_name = line.split("=", 1)[1].strip().strip('"\'')
                            break
                if project_name:
                    break
            except UnicodeDecodeError:
                continue

        if not project_name:
            project_name = project_dir.name

    # Determine output path
    if output_path is None:
        output_path = project_dir.parent / f"{project_name}.pyz"
    else:
        output_path = Path(output_path)

    output_path = output_path.resolve()

    # Create temporary directory for zipapp
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        # Copy project to temp directory
        temp_project = temp_path / "project"
        shutil.copytree(project_dir / "src", temp_project / "src")

        # Create __main__.py in the root that imports the package
        pkg_name = None
        for item in (temp_project / "src").iterdir():
            if item.is_dir() and not item.name.startswith("__"):
                pkg_name = item.name
                break

        if pkg_name is None:
            raise PackagerError("No package found in src/ directory")

        # Copy __main__.py to root
        main_py = temp_project / "src" / pkg_name / "__main__.py"
        if not main_py.exists():
            raise PackagerError(f"__main__.py not found: {main_py}")

        shutil.copy(main_py, temp_project / "__main__.py")

        # Create the pyz file
        try:
            import zipapp

            # Don't specify main parameter when __main__.py exists
            zipapp.create_archive(
                temp_project,
                target=output_path,
                interpreter="/usr/bin/env python3",
                compressed=True,
            )
        except Exception as e:
            raise PackagerError(f"Failed to create pyz archive: {e}")

        # Add dependencies if requested
        if include_deps:
            dependencies = find_dependencies(project_dir)
            for dep in dependencies:
                copy_dependency_to_pyz(output_path, dep)

    return output_path


def install_and_package(
    project_dir: str | Path,
    output_path: str | Path | None = None,
    use_uv: bool = True,
) -> Path:
    """Install project dependencies and package to .pyz.

    This installs the generated project as a package, then collects
    its dependencies to include in the .pyz file.

    Args:
        project_dir: Path to generated project directory
        output_path: Output path for .pyz file
        use_uv: Whether to use uv for faster installation

    Returns:
        Path to generated .pyz file

    Raises:
        PackagerError: If packaging fails
    """
    project_dir = Path(project_dir).resolve()

    # Install the project in development mode
    # This ensures dependencies are available for inspection
    try:
        if use_uv and shutil.which("uv"):
            subprocess.run(
                ["uv", "pip", "install", "-e", str(project_dir)],
                check=True,
                capture_output=True,
            )
        else:
            subprocess.run(
                [sys.executable, "-m", "pip", "install", "-e", str(project_dir)],
                check=True,
                capture_output=True,
            )
    except subprocess.CalledProcessError as e:
        raise PackagerError(f"Failed to install project: {e.stderr.decode()}")

    # Package the project
    return package_to_pyz(project_dir, output_path, include_deps=True)
