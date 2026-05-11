"""Tests for PYZ packager."""

import zipfile
from pathlib import Path
from unittest import mock

import pytest

from cli4agent.generator.packager import (
    PackagerError,
    find_dependencies,
    copy_dependency_to_pyz,
    package_to_pyz,
)


class TestFindDependencies:
    """Test find_dependencies function."""

    def test_find_dependencies_no_project_dir(self):
        """Test with non-existent project directory."""
        result = find_dependencies(Path("/nonexistent/path"))
        assert result == []

    def test_find_dependencies_no_pyproject(self):
        """Test with directory without pyproject.toml."""
        with pytest.MonkeyPatch.context() as m:
            temp_dir = Path("/tmp/test_no_pyproject")
            temp_dir.mkdir(exist_ok=True)

            result = find_dependencies(temp_dir)
            assert result == []

            temp_dir.rmdir()

    def test_find_dependencies_with_websockets(self, tmp_path):
        """Test detecting websockets dependency."""
        # Create a temporary project structure
        temp_dir = tmp_path / "test_with_ws"
        temp_dir.mkdir()
        (temp_dir / "pyproject.toml").write_text(
            "[project]\n"
            "name = 'test'\n"
            "dependencies = ['websockets>=12.0']\n"
        )
        src_dir = temp_dir / "src" / "test"
        src_dir.mkdir(parents=True)
        (src_dir / "client.py").write_text("import websockets\n")

        result = find_dependencies(temp_dir)
        assert "websockets" in result

    def test_find_dependencies_without_websockets(self, tmp_path):
        """Test project without websockets dependency."""
        temp_dir = tmp_path / "test_no_ws"
        temp_dir.mkdir()
        (temp_dir / "pyproject.toml").write_text(
            "[project]\n"
            "name = 'test'\n"
            "dependencies = ['requests>=2.0']\n"
        )
        src_dir = temp_dir / "src" / "test"
        src_dir.mkdir(parents=True)
        (src_dir / "client.py").write_text("import json\n")

        result = find_dependencies(temp_dir)
        assert "websockets" not in result


class TestCopyDependencyToPyz:
    """Test copy_dependency_to_pyz function."""

    def test_copy_nonexistent_dependency(self, tmp_path):
        """Test copying non-existent dependency."""
        pyz_path = tmp_path / "test.pyz"
        pyz_path.touch()

        # Mock importlib.util.find_spec to return None
        with mock.patch("importlib.util.find_spec", return_value=None):
            # Should not raise, just print warning
            copy_dependency_to_pyz(pyz_path, "nonexistent_package")

    def test_copy_dependency_success(self, tmp_path):
        """Test successful dependency copy."""
        pyz_path = tmp_path / "test.pyz"

        # Create a simple .pyz file
        with zipfile.ZipFile(pyz_path, "w") as zf:
            zf.writestr("__main__.py", "print('test')")

        # Mock a simple package spec
        mock_spec = mock.Mock()
        mock_spec.origin = str(tmp_path / "test_package" / "__init__.py")
        mock_spec.submodule_search_locations = [str(tmp_path / "test_package")]

        # Create the mock package
        pkg_dir = tmp_path / "test_package"
        pkg_dir.mkdir()
        (pkg_dir / "__init__.py").write_text("# test package")

        with mock.patch("importlib.util.find_spec", return_value=mock_spec):
            copy_dependency_to_pyz(pyz_path, "test_package")

            # Verify the package was added
            with zipfile.ZipFile(pyz_path, "r") as zf:
                assert "test_package/__init__.py" in zf.namelist()


class TestPackageToPyz:
    """Test package_to_pyz function."""

    def test_package_nonexistent_directory(self, tmp_path):
        """Test packaging non-existent directory."""
        with pytest.raises(PackagerError) as exc_info:
            package_to_pyz("/nonexistent/path", tmp_path / "output.pyz")

        assert "not found" in str(exc_info.value).lower()

    def test_package_missing_pyproject(self, tmp_path):
        """Test packaging directory without pyproject.toml."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        with pytest.raises(PackagerError) as exc_info:
            package_to_pyz(project_dir)

        assert "pyproject.toml" in str(exc_info.value).lower()

    def test_package_missing_main_py(self, tmp_path):
        """Test packaging project without __main__.py."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()
        (project_dir / "pyproject.toml").write_text("name = 'test'")

        src_dir = project_dir / "src" / "test"
        src_dir.mkdir(parents=True)
        # Don't create __main__.py

        with pytest.raises(PackagerError) as exc_info:
            package_to_pyz(project_dir)

        assert "__main__.py" in str(exc_info.value).lower()

    def test_package_success(self, tmp_path):
        """Test successful packaging."""
        # Create a minimal project structure
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        (project_dir / "pyproject.toml").write_text("name = 'test-cli'")

        src_dir = project_dir / "src" / "test_cli"
        src_dir.mkdir(parents=True)

        (src_dir / "__init__.py").write_text("")
        (src_dir / "__main__.py").write_text("""
def main():
    print("Hello from test CLI")

if __name__ == "__main__":
    main()
""")
        (src_dir / "cli.py").write_text("pass")

        output_path = tmp_path / "output.pyz"

        result = package_to_pyz(project_dir, output_path, include_deps=False)

        # Verify output file exists
        assert result.exists()
        assert result == output_path

        # Verify it's a valid zip file
        assert zipfile.is_zipfile(result)

        # Verify __main__.py is in the archive
        with zipfile.ZipFile(result, "r") as zf:
            assert "__main__.py" in zf.namelist()

    def test_package_with_custom_output_path(self, tmp_path):
        """Test packaging with custom output path."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        (project_dir / "pyproject.toml").write_text("name = 'test-cli'")

        src_dir = project_dir / "src" / "test_cli"
        src_dir.mkdir(parents=True)
        (src_dir / "__init__.py").write_text("")
        (src_dir / "__main__.py").write_text("def main(): pass")

        custom_output = tmp_path / "custom_name.pyz"

        result = package_to_pyz(project_dir, custom_output, include_deps=False)

        assert result == custom_output
        assert custom_output.exists()

    def test_package_default_output_name(self, tmp_path):
        """Test packaging with default output name."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        # Use proper [project] table format
        (project_dir / "pyproject.toml").write_text(
            "[project]\n"
            "name = 'my-test-cli'\n"
        )

        src_dir = project_dir / "src" / "my_test_cli"
        src_dir.mkdir(parents=True)
        (src_dir / "__init__.py").write_text("")
        (src_dir / "__main__.py").write_text("def main(): pass")

        # Don't specify output_path - should default to project_dir.parent / name.pyz
        result = package_to_pyz(project_dir, include_deps=False)

        # Should be in parent directory with name from pyproject.toml
        expected_path = tmp_path / "my-test-cli.pyz"
        assert result == expected_path
        assert result.exists()

    def test_package_includes_dependencies(self, tmp_path):
        """Test that dependencies are included when requested."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        (project_dir / "pyproject.toml").write_text("name = 'test-cli'")

        src_dir = project_dir / "src" / "test_cli"
        src_dir.mkdir(parents=True)
        (src_dir / "__init__.py").write_text("")
        (src_dir / "__main__.py").write_text("def main(): pass")
        (src_dir / "client.py").write_text("import websockets")

        output_path = tmp_path / "output.pyz"

        # Mock find_dependencies to return websockets
        with mock.patch("cli4agent.generator.packager.find_dependencies", return_value=["websockets"]):
            # Mock copy_dependency_to_pyz to avoid actual import
            with mock.patch("cli4agent.generator.packager.copy_dependency_to_pyz") as mock_copy:
                result = package_to_pyz(project_dir, output_path, include_deps=True)

                # Verify copy_dependency_to_pyz was called
                mock_copy.assert_called_once_with(output_path, "websockets")

    def test_package_finds_package_name(self, tmp_path):
        """Test that package name is correctly detected from src directory."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        (project_dir / "pyproject.toml").write_text("name = 'test-cli'")

        # Create package with different name than in pyproject.toml
        src_dir = project_dir / "src" / "actual_package"
        src_dir.mkdir(parents=True)
        (src_dir / "__init__.py").write_text("")
        (src_dir / "__main__.py").write_text("def main(): pass")

        output_path = tmp_path / "output.pyz"

        # Should succeed by finding the actual package directory
        result = package_to_pyz(project_dir, output_path, include_deps=False)

        assert result.exists()

    def test_package_error_on_no_package(self, tmp_path):
        """Test error when no package is found in src directory."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        (project_dir / "pyproject.toml").write_text("name = 'test-cli'")

        src_dir = project_dir / "src"
        src_dir.mkdir(parents=True)
        # Don't create any package directory

        with pytest.raises(PackagerError) as exc_info:
            package_to_pyz(project_dir, include_deps=False)

        assert "package" in str(exc_info.value).lower()

    def test_package_with_invalid_pyproject_name(self, tmp_path):
        """Test packaging with malformed pyproject.toml."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        # Create pyproject.toml without name field
        (project_dir / "pyproject.toml").write_text("[project]\nversion = '1.0.0'\n")

        src_dir = project_dir / "src" / "test_cli"
        src_dir.mkdir(parents=True)
        (src_dir / "__init__.py").write_text("")
        (src_dir / "__main__.py").write_text("def main(): pass")

        # Should use directory name as fallback
        result = package_to_pyz(project_dir, include_deps=False)

        assert result.exists()

    def test_package_creates_compressed_archive(self, tmp_path):
        """Test that the created archive is compressed."""
        project_dir = tmp_path / "test_project"
        project_dir.mkdir()

        (project_dir / "pyproject.toml").write_text("name = 'test-cli'")

        src_dir = project_dir / "src" / "test_cli"
        src_dir.mkdir(parents=True)
        (src_dir / "__init__.py").write_text("")
        (src_dir / "__main__.py").write_text("def main(): pass")

        output_path = tmp_path / "output.pyz"

        result = package_to_pyz(project_dir, output_path, include_deps=False)

        # Verify the archive uses compression
        with zipfile.ZipFile(result, "r") as zf:
            # Check that files are compressed (compression method should not be ZIP_STORED)
            for info in zf.infolist():
                # If any file uses compression, the archive is compressed
                if info.compress_type != zipfile.ZIP_STORED:
                    return  # Test passes

        pytest.fail("Archive appears to be uncompressed")
