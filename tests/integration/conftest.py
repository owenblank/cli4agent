"""Configuration and fixtures for integration tests."""

import pytest
import subprocess
import json
import tempfile
from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError


def _patch_github_spec_conflicts(spec_dict: dict) -> dict:
    """Patch parameter name conflicts in GitHub API spec.

    Renames path parameter 'name' to 'variable_name' in endpoints that
    also have a body parameter 'name', to avoid argparse conflicts.

    Args:
        spec_dict: The parsed OpenAPI spec as dict

    Returns:
        The patched spec dict
    """
    # 需要修补的端点路径
    paths_to_patch = [
        "/orgs/{org}/actions/variables/{name}",
        "/repos/{owner}/{repo}/actions/variables/{name}",
        "/repos/{owner}/{repo}/environments/{environment_name}/variables/{name}",
    ]

    paths = spec_dict.get("paths", {})
    components = spec_dict.get("components", {})

    for old_path, path_item in list(paths.items()):
        if old_path in paths_to_patch:
            # 创建新的路径（将 {name} 改为 {variable_name}）
            new_path = old_path.replace("{name}", "{variable_name}")

            # 移除旧路径
            del paths[old_path]

            # 添加新路径
            paths[new_path] = path_item

            # 更新路径中的参数定义
            for method, operation in path_item.items():
                if method.lower() in ["get", "post", "put", "delete", "patch", "options", "head"]:
                    parameters = operation.get("parameters", [])
                    for i, param_def in enumerate(parameters):
                        # 检查是否是引用
                        if "$ref" in param_def:
                            ref = param_def["$ref"]
                            if ref.endswith("/variable-name"):
                                # 创建新的参数引用
                                new_ref = ref.replace("variable-name", "variable-name-2")
                                # 添加新的组件参数
                                if "parameters" not in components:
                                    components["parameters"] = {}

                                # 复制原参数定义并改名
                                original_param = components["parameters"].get("variable-name", {})
                                if original_param:
                                    components["parameters"]["variable-name-2"] = {
                                        **original_param,
                                        "name": "variable_name"
                                    }

                                # 更新引用
                                parameters[i] = {"$ref": new_ref}

    return spec_dict


def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "e2e: marks tests as end-to-end tests (require network)"
    )
    config.addinivalue_line(
        "markers", "jsonplaceholder: marks tests for JSONPlaceholder API"
    )
    config.addinivalue_line(
        "markers", "github: marks tests for GitHub API"
    )
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )


@pytest.fixture(scope="session")
def openapi_cache_dir(tmp_path_factory):
    """Cache directory for downloaded OpenAPI specs.

    This fixture is session-scoped so specs are downloaded once and reused
    across all tests.
    """
    cache_dir = tmp_path_factory.mktemp("openapi_cache")
    return cache_dir


@pytest.fixture(scope="session")
def github_spec(openapi_cache_dir):
    """Load GitHub OpenAPI spec from local file.

    Returns:
        dict: The parsed OpenAPI specification

    Note:
        The GitHub API spec is very large (500+ endpoints).
        Uses local file at tests/fixtures/github-api.yaml.
    """
    import cli4agent
    cli4agent_dir = Path(cli4agent.__file__).parent.parent.parent
    spec_path = cli4agent_dir / "tests" / "fixtures" / "github-api.yaml"

    if not spec_path.exists():
        pytest.skip(f"GitHub spec file not found at {spec_path}")

    # Parse the spec
    from cli4agent.openapi.parser import load_openapi_spec, parse_openapi_dict
    spec_dict = load_openapi_spec(str(spec_path))

    # Patch parameter conflicts
    spec_dict = _patch_github_spec_conflicts(spec_dict)

    # Return patched spec
    return parse_openapi_dict(spec_dict)


@pytest.fixture(scope="function")
def jsonplaceholder_spec(openapi_cache_dir):
    """Create a minimal JSONPlaceholder OpenAPI spec.

    JSONPlaceholder doesn't provide an official OpenAPI spec, so we
    create a minimal one covering the main endpoints.

    Returns:
        dict: The parsed OpenAPI specification
    """
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "JSONPlaceholder API",
            "description": "Fake REST API for testing and prototyping",
            "version": "1.0.0"
        },
        "servers": [
            {"url": "https://jsonplaceholder.typicode.com"}
        ],
        "paths": {
            "/posts": {
                "get": {
                    "operationId": "getPosts",
                    "summary": "Get all posts",
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"$ref": "#/components/schemas/Post"}
                                    }
                                }
                            }
                        }
                    }
                },
                "post": {
                    "operationId": "createPost",
                    "summary": "Create a post",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "content": {"type": "string"},
                                        "userId": {"type": "integer"}
                                    },
                                    "required": ["title"]
                                }
                            }
                        }
                    },
                    "responses": {
                        "201": {
                            "description": "Created",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/Post"}
                                }
                            }
                        }
                    }
                }
            },
            "/posts/{postId}": {
                "get": {
                    "operationId": "getPostById",
                    "summary": "Get post by ID",
                    "parameters": [
                        {
                            "name": "postId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/Post"}
                                }
                            }
                        }
                    }
                },
                "put": {
                    "operationId": "updatePost",
                    "summary": "Update post",
                    "parameters": [
                        {
                            "name": "postId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"}
                        }
                    ],
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "title": {"type": "string"},
                                        "content": {"type": "string"},
                                        "userId": {"type": "integer"}
                                    },
                                    "required": ["title"]
                                }
                            }
                        }
                    },
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/Post"}
                                }
                            }
                        }
                    }
                },
                "delete": {
                    "operationId": "deletePost",
                    "summary": "Delete post",
                    "parameters": [
                        {
                            "name": "postId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Success"
                        }
                    }
                }
            },
            "/posts/{postId}/comments": {
                "get": {
                    "operationId": "getPostComments",
                    "summary": "Get comments for a post",
                    "parameters": [
                        {
                            "name": "postId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"$ref": "#/components/schemas/Comment"}
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/users": {
                "get": {
                    "operationId": "getUsers",
                    "summary": "Get all users",
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "array",
                                        "items": {"$ref": "#/components/schemas/User"}
                                    }
                                }
                            }
                        }
                    }
                }
            },
            "/users/{userId}": {
                "get": {
                    "operationId": "getUserById",
                    "summary": "Get user by ID",
                    "parameters": [
                        {
                            "name": "userId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"}
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/User"}
                                }
                            }
                        }
                    }
                }
            }
        },
        "components": {
            "schemas": {
                "Post": {
                    "type": "object",
                    "properties": {
                        "userId": {"type": "integer"},
                        "id": {"type": "integer"},
                        "title": {"type": "string"},
                        "content": {"type": "string"}
                    }
                },
                "NewPost": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "content": {"type": "string"},
                        "userId": {"type": "integer"}
                    },
                    "required": ["title"]
                },
                "Comment": {
                    "type": "object",
                    "properties": {
                        "postId": {"type": "integer"},
                        "id": {"type": "integer"},
                        "name": {"type": "string"},
                        "email": {"type": "string"},
                        "content": {"type": "string"}
                    }
                },
                "User": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "integer"},
                        "name": {"type": "string"},
                        "username": {"type": "string"},
                        "email": {"type": "string"}
                    }
                }
            }
        }
    }

    from cli4agent.openapi.parser import parse_openapi_dict
    return parse_openapi_dict(spec)


def generate_cli_for_spec(api_spec, output_dir: str) -> str:
    """Generate a CLI from an API spec.

    Args:
        api_spec: APISpec object
        output_dir: Output directory path

    Returns:
        str: Package name of the generated CLI
    """
    from cli4agent.generator.openapi_generator import generate_openapi_cli
    from cli4agent.utils.naming import make_valid_identifier

    generate_openapi_cli(api_spec, output_dir)
    # The generator converts hyphens to underscores for package names
    return make_valid_identifier(api_spec.name.replace("-", "_"))


def run_cli_command(cli_dir: Path, command_args: list, timeout: int = 30):
    """Run a generated CLI command and return the result.

    Args:
        cli_dir: Directory containing the generated CLI
        command_args: List of command arguments (e.g., ['list-pets', '--limit', '5'])
        timeout: Command timeout in seconds

    Returns:
        subprocess.CompletedProcess: The result of running the command

    Raises:
        subprocess.TimeoutExpired: If command times out
        RuntimeError: If command fails (non-zero exit code)
    """
    # Find the package name from the directory structure
    src_dir = cli_dir / "src"
    if not src_dir.exists():
        raise RuntimeError(f"Invalid CLI directory structure: {cli_dir}")

    # Get the package name (should be the only directory in src/)
    package_dirs = [d for d in src_dir.iterdir() if d.is_dir() and not d.name.startswith("__")]
    if not package_dirs:
        raise RuntimeError(f"No package found in {src_dir}")

    package_name = package_dirs[0].name

    # Build the command: python -m <package_name> <command_args>
    # Use PYTHONPATH to make the package importable
    import os
    import sys
    env = os.environ.copy()
    env["PYTHONPATH"] = str(src_dir) + ":" + env.get("PYTHONPATH", "")

    cmd = [sys.executable, "-m", package_name] + command_args

    # Run the command
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
    )

    return result


def run_cli_command_and_parse_json(cli_dir: Path, command_args: list, timeout: int = 30) -> dict:
    """Run a CLI command and parse the JSON output.

    Args:
        cli_dir: Directory containing the generated CLI
        command_args: List of command arguments
        timeout: Command timeout in seconds

    Returns:
        dict: Parsed JSON response

    Raises:
        RuntimeError: If command fails or output is not valid JSON
    """
    result = run_cli_command(cli_dir, command_args, timeout)

    if result.returncode != 0:
        raise RuntimeError(
            f"CLI command failed with exit code {result.returncode}\n"
            f"Command: python -m <package> {' '.join(command_args)}\n"
            f"stderr: {result.stderr}\n"
            f"stdout: {result.stdout}"
        )

    if not result.stdout.strip():
        raise RuntimeError(
            f"CLI command produced no output\n"
            f"Command: {' '.join(command_args)}\n"
            f"stderr: {result.stderr}"
        )

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"CLI command output is not valid JSON\n"
            f"Command: {' '.join(command_args)}\n"
            f"Output: {result.stdout[:500]}"
        ) from e
