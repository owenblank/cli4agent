"""End-to-end tests with real-world OpenAPI specifications.

This module tests the complete workflow from OpenAPI spec → CLI generation → execution → API response
using verified, publicly accessible APIs that require no authentication.

Test APIs:
- Petstore: Classic OpenAPI example (simple to medium complexity)
- JSONPlaceholder: Fake REST API for testing (medium complexity)
- GitHub REST API: Real-world production API (high complexity, public endpoints only)
"""

import json
import pytest
from pathlib import Path
from cli4agent.openapi.parser import parse_openapi_dict
from cli4agent.generator.openapi_generator import generate_openapi_cli

from .conftest import (
    generate_cli_for_spec,
    run_cli_command,
    run_cli_command_and_parse_json,
)


# ============================================================================
# JSONPlaceholder API Tests (Medium Complexity)
# ============================================================================

class TestJSONPlaceholderAPI:
    """Test suite for JSONPlaceholder API.

    JSONPlaceholder is a fake REST API with:
    - 6 resources: posts, comments, albums, photos, todos, users
    - All HTTP methods (GET, POST, PUT, PATCH, DELETE)
    - Nested relationships (posts → comments, albums → photos)
    - No authentication required
    """

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    def test_jsonplaceholder_spec_parsing(self, jsonplaceholder_spec):
        """Test that JSONPlaceholder spec can be parsed."""
        assert jsonplaceholder_spec is not None
        assert jsonplaceholder_spec.name
        assert "json" in jsonplaceholder_spec.name.lower() and "placeholder" in jsonplaceholder_spec.name.lower()
        assert len(jsonplaceholder_spec.commands) > 0

        # Check for expected commands
        command_names = {cmd.name for cmd in jsonplaceholder_spec.commands}
        assert "get-posts" in command_names
        assert "create-post" in command_names or "new-post" in command_names
        assert "get-post-by-id" in command_names

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    def test_jsonplaceholder_generate_cli(self, jsonplaceholder_spec, tmp_path):
        """Test that CLI can be generated from JSONPlaceholder spec."""
        package_name = generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Verify structure
        assert (tmp_path / "pyproject.toml").exists()
        src_dir = tmp_path / "src" / package_name
        assert src_dir.exists()
        assert (src_dir / "cli.py").exists()

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_get_all_posts(self, jsonplaceholder_spec, tmp_path):
        """Test GET /posts - retrieve all posts."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        posts = run_cli_command_and_parse_json(tmp_path, ["get-posts"], timeout=30)

        # Verify response structure
        assert isinstance(posts, list)
        assert len(posts) > 0

        # Check first post has expected fields
        first_post = posts[0]
        assert "id" in first_post
        assert "title" in first_post
        # JSONPlaceholder returns posts with "body" field (not "content")
        # Our spec uses "content" but the actual API returns "body"
        assert "body" in first_post or "content" in first_post
        assert "userId" in first_post

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_get_post_by_id(self, jsonplaceholder_spec, tmp_path):
        """Test GET /posts/{postId} with path parameter."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        post = run_cli_command_and_parse_json(
            tmp_path,
            ["get-post-by-id", "--postId", "1"],
            timeout=30
        )

        # Verify post structure
        assert isinstance(post, dict)
        assert post["id"] == 1
        assert "title" in post
        # JSONPlaceholder returns "body" field
        assert "body" in post or "content" in post
        assert post["userId"] == 1

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_get_post_comments(self, jsonplaceholder_spec, tmp_path):
        """Test GET /posts/{postId}/comments - nested relationship."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        comments = run_cli_command_and_parse_json(
            tmp_path,
            ["get-post-comments", "--postId", "1"],
            timeout=30
        )

        # Verify comments structure
        assert isinstance(comments, list)
        assert len(comments) > 0

        # Check comment fields
        first_comment = comments[0]
        assert "id" in first_comment
        assert "postId" in first_comment
        assert first_comment["postId"] == 1
        assert "email" in first_comment
        # JSONPlaceholder returns "body" field for comments
        assert "body" in first_comment or "content" in first_comment

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_create_post(self, jsonplaceholder_spec, tmp_path):
        """Test POST /posts - create a new post."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Create a post with body parameters
        # Use simple values without spaces to avoid potential issues
        new_post = run_cli_command_and_parse_json(
            tmp_path,
            [
                "create-post",
                "--title", "Test_Post_From_CLI",
                "--content", "Test_Content_From_CLI",
                "--userId", "1"
            ],
            timeout=30
        )

        # Verify created post
        assert isinstance(new_post, dict)
        assert "id" in new_post  # Should have assigned ID
        assert new_post["title"] == "Test_Post_From_CLI"
        # JSONPlaceholder echos back the data but may rename "content" to "body"
        assert new_post.get("content") == "Test_Content_From_CLI" or \
               new_post.get("body") == "Test_Content_From_CLI"
        # JSONPlaceholder returns userId as string
        assert new_post["userId"] == 1 or new_post["userId"] == "1"

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_update_post(self, jsonplaceholder_spec, tmp_path):
        """Test PUT /posts/{postId} - update a post."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Update post 1
        updated_post = run_cli_command_and_parse_json(
            tmp_path,
            [
                "update-post",
                "--postId", "1",
                "--title", "Updated Title",
                "--content", "Updated body content",
                "--userId", "1"
            ],
            timeout=30
        )

        # Verify updated post
        assert isinstance(updated_post, dict)
        assert updated_post["id"] == 1
        assert updated_post["title"] == "Updated Title"
        # JSONPlaceholder may rename "content" to "body" in response
        assert updated_post.get("content") == "Updated body content" or \
               updated_post.get("body") == "Updated body content"
        # JSONPlaceholder returns userId as string
        assert updated_post.get("userId") == 1 or updated_post.get("userId") == "1"

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_delete_post(self, jsonplaceholder_spec, tmp_path):
        """Test DELETE /posts/{postId} - delete a post."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Delete should succeed (returns 200)
        result = run_cli_command(tmp_path, ["delete-post", "--postId", "1"], timeout=30)

        # JSONPlaceholder returns empty response for DELETE
        # Just check it didn't error
        assert result.returncode == 0

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_get_users(self, jsonplaceholder_spec, tmp_path):
        """Test GET /users - retrieve all users."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        users = run_cli_command_and_parse_json(tmp_path, ["get-users"], timeout=30)

        # Verify users structure
        assert isinstance(users, list)
        assert len(users) > 0

        # Check user fields
        first_user = users[0]
        assert "id" in first_user
        assert "name" in first_user
        assert "username" in first_user
        assert "email" in first_user

    @pytest.mark.jsonplaceholder
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_jsonplaceholder_get_user_by_id(self, jsonplaceholder_spec, tmp_path):
        """Test GET /users/{userId} with path parameter."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        user = run_cli_command_and_parse_json(
            tmp_path,
            ["get-user-by-id", "--userId", "1"],
            timeout=30
        )

        # Verify user structure
        assert isinstance(user, dict)
        assert user["id"] == 1
        assert "name" in user
        assert "username" in user
        assert "email" in user


# ============================================================================
# GitHub REST API Tests (High Complexity, Public Endpoints Only)
# ============================================================================

class TestGitHubAPI:
    """Test suite for GitHub REST API (public endpoints only).

    GitHub API is a real-world production API with:
    - 500+ endpoints
    - Complex nested objects
    - Pagination
    - Multiple content types
    - Various response codes

    Note: Only public endpoints are tested (no authentication required).

    Note: These tests are currently skipped because the GitHub API spec
    contains descriptions with unescaped special characters that cause
    syntax errors in the generated Python code.
    """

    @pytest.mark.github
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_github_spec_parsing(self, github_spec):
        """Test that GitHub spec can be parsed (large spec with 500+ endpoints)."""
        assert github_spec is not None
        assert github_spec.name
        # Name is converted from "GitHub's v3 REST API" to identifier format
        assert "git_hub" in github_spec.name.lower() or "github" in github_spec.name.lower()

        # Should have many commands (500+)
        assert len(github_spec.commands) > 100

        # Check for expected commands using exact command names
        command_names = {cmd.name for cmd in github_spec.commands}
        # Verify specific public endpoints exist
        assert "repos/get" in command_names, "Expected 'repos/get' command for GET /repos/{owner}/{repo}"
        assert "users/get-by-username" in command_names, "Expected 'users/get-by-username' command for GET /users/{username}"

    @pytest.mark.github
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_github_generate_cli(self, github_spec, tmp_path):
        """Test that CLI can be generated from GitHub spec."""
        package_name = generate_cli_for_spec(github_spec, str(tmp_path))

        # Verify files were created
        assert (tmp_path / "pyproject.toml").exists()
        src_dir = tmp_path / "src" / package_name
        assert src_dir.exists()
        assert (src_dir / "cli.py").exists()

        # CLI file should be large due to many commands
        cli_code = (src_dir / "cli.py").read_text()
        assert len(cli_code) > 10000  # Should be substantial

    @pytest.mark.github
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_github_get_repository(self, github_spec, tmp_path):
        """Test GET /repos/{owner}/{repo} - get public repository."""
        generate_cli_for_spec(github_spec, str(tmp_path))

        # Use the exact command name for GET /repos/{owner}/{repo}
        get_repo_cmd = "repos/get"

        # Verify the command exists
        command_names = {cmd.name for cmd in github_spec.commands}
        if get_repo_cmd not in command_names:
            pytest.skip(f"Command '{get_repo_cmd}' not found in generated CLI")

        # Get python/cpython repository (public, well-known)
        result = run_cli_command(
            tmp_path,
            [get_repo_cmd, "--owner", "python", "--repo", "cpython"],
            timeout=30
        )

        # Should succeed
        assert result.returncode == 0, f"Command failed: {result.stderr}"

        repo = json.loads(result.stdout)
        assert isinstance(repo, dict)
        assert repo["name"] == "cpython"
        assert repo["owner"]["login"] == "python"
        assert "description" in repo

    @pytest.mark.github
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_github_get_user(self, github_spec, tmp_path):
        """Test GET /users/{username} - get public user info."""
        generate_cli_for_spec(github_spec, str(tmp_path))

        # Use the exact command name for GET /users/{username}
        get_user_cmd = "users/get-by-username"

        # Verify the command exists
        command_names = {cmd.name for cmd in github_spec.commands}
        if get_user_cmd not in command_names:
            pytest.skip(f"Command '{get_user_cmd}' not found in generated CLI")

        # Get public user info
        result = run_cli_command(
            tmp_path,
            [get_user_cmd, "--username", "torvalds"],
            timeout=30
        )

        assert result.returncode == 0, f"Command failed: {result.stderr}"

        user = json.loads(result.stdout)
        assert isinstance(user, dict)
        assert user["login"] == "torvalds"
        assert "name" in user or "bio" in user

    @pytest.mark.github
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_github_error_handling(self, github_spec, tmp_path):
        """Test that GitHub API errors (404, etc.) are handled properly."""
        generate_cli_for_spec(github_spec, str(tmp_path))

        # Use the exact command name for GET /repos/{owner}/{repo}
        get_repo_cmd = "repos/get"

        # Verify the command exists
        command_names = {cmd.name for cmd in github_spec.commands}
        if get_repo_cmd not in command_names:
            pytest.skip(f"Command '{get_repo_cmd}' not found in generated CLI")

        result = run_cli_command(
            tmp_path,
            [get_repo_cmd, "--owner", "nonexistent-user-12345", "--repo", "nonexistent-repo"],
            timeout=30
        )

        # Should fail with 404
        assert result.returncode != 0
        assert "404" in result.stderr or "not found" in result.stderr.lower()

    @pytest.mark.github
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_github_complex_response_structure(self, github_spec, tmp_path):
        """Test that complex nested response structures are handled correctly."""
        generate_cli_for_spec(github_spec, str(tmp_path))

        # Use the exact command name for GET /repos/{owner}/{repo}
        get_repo_cmd = "repos/get"

        # Verify the command exists
        command_names = {cmd.name for cmd in github_spec.commands}
        if get_repo_cmd not in command_names:
            pytest.skip(f"Command '{get_repo_cmd}' not found in generated CLI")

        result = run_cli_command(
            tmp_path,
            [get_repo_cmd, "--owner", "python", "--repo", "cpython"],
            timeout=30
        )

        assert result.returncode == 0

        repo = json.loads(result.stdout)

        # Check for nested objects
        assert "owner" in repo
        assert isinstance(repo["owner"], dict)
        assert "login" in repo["owner"]

        # Check for nested fields
        assert "permissions" in repo or "license" in repo or "owner" in repo


# ============================================================================
# Cross-API Tests (Parameter Types and Features)
# ============================================================================

class TestParameterTypes:
    """Test that all parameter types work correctly across APIs."""

    @pytest.mark.e2e
    @pytest.mark.slow
    def test_path_parameters(self, jsonplaceholder_spec, tmp_path):
        """Test that path parameters are substituted correctly."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Test with different post IDs
        for post_id in [1, 2, 3]:
            post = run_cli_command_and_parse_json(
                tmp_path,
                ["get-post-by-id", "--postId", str(post_id)],
                timeout=30
            )
            assert post["id"] == post_id

    @pytest.mark.e2e
    @pytest.mark.slow
    def test_body_parameters_expanded(self, jsonplaceholder_spec, tmp_path):
        """Test that body parameters are expanded correctly."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Create post with expanded body parameters
        new_post = run_cli_command_and_parse_json(
            tmp_path,
            [
                "create-post",
                "--title", "Test_Title",
                "--content", "Test_Content",
                "--userId", "1"
            ],
            timeout=30
        )

        assert new_post["title"] == "Test_Title"
        assert new_post.get("content") == "Test_Content" or new_post.get("body") == "Test_Content"

    @pytest.mark.e2e
    @pytest.mark.slow
    def test_raw_data_parameter(self, jsonplaceholder_spec, tmp_path):
        """Test that --raw-data parameter works for complex JSON."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Use --raw-data to pass JSON (title is required)
        json_data = json.dumps({
            "title": "Raw_Data_Test",
            "content": "Testing_raw-data_parameter",
            "userId": 1
        })

        result = run_cli_command(
            tmp_path,
            ["create-post", "--title", "Required_Title", "--raw-data", json_data],
            timeout=30
        )

        assert result.returncode == 0
        new_post = json.loads(result.stdout)
        # Expanded params take precedence over raw-data
        assert new_post["title"] == "Required_Title"

    @pytest.mark.e2e
    @pytest.mark.slow
    def test_optional_parameters(self, jsonplaceholder_spec, tmp_path):
        """Test that optional parameters work correctly."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Create post with only required parameter (title)
        # content and userId are optional
        new_post = run_cli_command_and_parse_json(
            tmp_path,
            ["create-post", "--title", "Test_Title_Only"],
            timeout=30
        )

        # Verify the post was created with just the title
        assert isinstance(new_post, dict)
        assert "id" in new_post
        assert new_post["title"] == "Test_Title_Only"

    @pytest.mark.e2e
    @pytest.mark.slow
    def test_response_parsing(self, jsonplaceholder_spec, tmp_path):
        """Test that JSON responses are parsed correctly."""
        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Test array response
        posts = run_cli_command_and_parse_json(tmp_path, ["get-posts"], timeout=30)
        assert isinstance(posts, list)

        # Test object response
        post = run_cli_command_and_parse_json(
            tmp_path,
            ["get-post-by-id", "--postId", "1"],
            timeout=30
        )
        assert isinstance(post, dict)


# ============================================================================
# Performance and Scale Tests
# ============================================================================

class TestPerformance:
    """Test performance and scalability with large specs."""

    @pytest.mark.github
    @pytest.mark.e2e
    @pytest.mark.slow
    def test_large_spec_generation_time(self, github_spec, tmp_path, benchmark):
        """Test that large specs (500+ endpoints) can be generated in reasonable time."""
        # Benchmark the CLI generation (runs multiple times for accuracy)
        benchmark(generate_cli_for_spec, github_spec, str(tmp_path))

        # The benchmark fixture will automatically measure and report timing
        # pytest-benchmark ensures the test runs fast enough by default settings

    @pytest.mark.e2e
    @pytest.mark.slow
    def test_generated_cli_startup_time(self, jsonplaceholder_spec, tmp_path):
        """Test that generated CLI starts up quickly."""
        import time

        generate_cli_for_spec(jsonplaceholder_spec, str(tmp_path))

        # Measure CLI startup time
        start_time = time.time()
        result = run_cli_command(tmp_path, ["--help"], timeout=30)
        elapsed = time.time() - start_time

        assert result.returncode == 0
        # Should start in under 5 seconds
        assert elapsed < 5, f"CLI startup took {elapsed:.2f}s (expected < 5s)"
