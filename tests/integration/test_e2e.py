"""End-to-end tests for the CLI generation.

These tests verify that the generated CLI code works correctly.
"""

import json
import tempfile
from pathlib import Path

from cli4agent.openapi.parser import parse_openapi_dict
from cli4agent.generator.openapi_generator import generate_openapi_cli


def test_generate_cli_with_path_params():
    """Test generating CLI with path parameters as named arguments."""
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Pet Store API",
            "version": "1.0.0",
        },
        "servers": [
            {"url": "https://petstore.example.com"},
        ],
        "paths": {
            "/pets/{petId}": {
                "get": {
                    "operationId": "getPetById",
                    "summary": "Get pet by ID",
                    "parameters": [
                        {
                            "name": "petId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "integer"},
                        },
                    ],
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {"type": "object"},
                                },
                            },
                        },
                    },
                },
            },
        },
    }

    # Parse and generate
    api_spec = parse_openapi_dict(spec)

    # Verify the command was parsed
    assert len(api_spec.commands) == 1
    cmd = api_spec.commands[0]
    assert cmd.name == "get-pet-by-id"
    assert len(cmd.parameters) == 1
    assert cmd.parameters[0].name == "petId"
    assert cmd.parameters[0].param_type == "path"

    # Generate CLI
    with tempfile.TemporaryDirectory() as tmpdir:
        generate_openapi_cli(api_spec, tmpdir)

        # Check generated files
        cli_file = Path(tmpdir) / "src" / "pet_store_api_cli" / "cli.py"
        assert cli_file.exists()

        cli_code = cli_file.read_text()

        # Verify that path parameter uses named argument (--petId)
        assert "--petId" in cli_code
        assert 'dest=' in cli_code and "petId" in cli_code

        # Verify the command function uses the named argument
        assert "args.petId" in cli_code


def test_generate_cli_with_body_params():
    """Test generating CLI with expanded body parameters."""
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "User API",
            "version": "1.0.0",
        },
        "servers": [
            {"url": "https://api.example.com"},
        ],
        "paths": {
            "/users": {
                "post": {
                    "operationId": "createUser",
                    "summary": "Create user",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "name": {"type": "string"},
                                        "email": {"type": "string"},
                                    },
                                    "required": ["name"],
                                },
                            },
                        },
                    },
                    "responses": {
                        "201": {
                            "description": "Created",
                        },
                    },
                },
            },
        },
    }

    # Parse and generate
    api_spec = parse_openapi_dict(spec)

    # Verify the command was parsed with expanded body params
    assert len(api_spec.commands) == 1
    cmd = api_spec.commands[0]

    # Should have raw-data parameter plus expanded parameters
    assert cmd.has_body
    assert len(cmd.parameters) == 3  # raw-data, name, email

    # Check for raw-data parameter
    raw_data_param = next(p for p in cmd.parameters if p.name == "raw-data")
    assert raw_data_param.param_type == "body"

    # Check for expanded parameters
    name_param = next(p for p in cmd.parameters if p.name == "name")
    assert name_param.param_type == "body"
    assert name_param.json_path == "name"
    assert name_param.required is True

    email_param = next(p for p in cmd.parameters if p.name == "email")
    assert email_param.param_type == "body"
    assert email_param.json_path == "email"
    assert email_param.required is False

    # Generate CLI
    with tempfile.TemporaryDirectory() as tmpdir:
        generate_openapi_cli(api_spec, tmpdir)

        # Check generated files
        cli_file = Path(tmpdir) / "src" / "user_api_cli" / "cli.py"
        assert cli_file.exists()

        cli_code = cli_file.read_text()

        # Verify that body parameters use named arguments
        assert "--name" in cli_code
        assert "--email" in cli_code
        assert "--raw-data" in cli_code

        # Verify that build_nested_data is imported and used
        assert "build_nested_data" in cli_code
        assert "body_args = [" in cli_code

        # Check utils module has build_nested_data function
        utils_file = Path(tmpdir) / "src" / "user_api_cli" / "utils.py"
        utils_code = utils_file.read_text()
        assert "def build_nested_data" in utils_code


def test_generate_cli_with_nested_body_params():
    """Test generating CLI with nested body parameters."""
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Order API",
            "version": "1.0.0",
        },
        "servers": [
            {"url": "https://api.example.com"},
        ],
        "paths": {
            "/orders": {
                "post": {
                    "operationId": "createOrder",
                    "summary": "Create order",
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "customer": {
                                            "type": "object",
                                            "properties": {
                                                "name": {"type": "string"},
                                                "email": {"type": "string"},
                                            },
                                        },
                                        "items": {
                                            "type": "array",
                                            "items": {"type": "string"},
                                        },
                                    },
                                },
                            },
                        },
                    },
                    "responses": {
                        "201": {
                            "description": "Created",
                        },
                    },
                },
            },
        },
    }

    # Parse and generate
    api_spec = parse_openapi_dict(spec)

    # Verify the command was parsed with expanded nested params
    assert len(api_spec.commands) == 1
    cmd = api_spec.commands[0]

    # Should have raw-data plus expanded parameters
    assert cmd.has_body
    assert len(cmd.parameters) == 4  # raw-data, customer.name, customer.email, items

    # Check for expanded nested parameters
    customer_name_param = next(p for p in cmd.parameters if p.name == "customer_name")
    assert customer_name_param.json_path == "customer.name"

    items_param = next(p for p in cmd.parameters if p.name == "items")
    assert items_param.json_path == "items"
    assert items_param.is_array is True

    # Generate CLI
    with tempfile.TemporaryDirectory() as tmpdir:
        generate_openapi_cli(api_spec, tmpdir)

        # Check generated files
        cli_file = Path(tmpdir) / "src" / "order_api_cli" / "cli.py"
        cli_code = cli_file.read_text()

        # Verify that nested parameters use dot notation
        assert "--customer_name" in cli_code
        assert "--customer_email" in cli_code
        assert "--items" in cli_code

        # Verify array parameter uses append action
        assert 'action="append"' in cli_code


def test_all_params_are_named():
    """Test that all parameters (path, query, body) use named arguments."""
    spec = {
        "openapi": "3.0.0",
        "info": {
            "title": "Test API",
            "version": "1.0.0",
        },
        "servers": [
            {"url": "https://api.example.com"},
        ],
        "paths": {
            "/users/{userId}": {
                "put": {
                    "operationId": "updateUser",
                    "summary": "Update user",
                    "parameters": [
                        {
                            "name": "userId",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                        },
                        {
                            "name": "verbose",
                            "in": "query",
                            "schema": {"type": "boolean"},
                        },
                    ],
                    "requestBody": {
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "name": {"type": "string"},
                                    },
                                },
                            },
                        },
                    },
                    "responses": {
                        "200": {
                            "description": "Success",
                        },
                    },
                },
            },
        },
    }

    # Parse and generate
    api_spec = parse_openapi_dict(spec)
    cmd = api_spec.commands[0]

    # All parameters should use named arguments
    for param in cmd.parameters:
        assert param.param_type in ("path", "query", "body")

    # Generate CLI
    with tempfile.TemporaryDirectory() as tmpdir:
        generate_openapi_cli(api_spec, tmpdir)

        cli_file = Path(tmpdir) / "src" / "test_api_cli" / "cli.py"
        cli_code = cli_file.read_text()

        # All parameters should use --flag syntax
        assert "--userId" in cli_code
        assert "--verbose" in cli_code
        assert "--name" in cli_code

        # Verify no positional arguments (no add_argument calls without --)
        # Count add_argument calls with -- prefix
        import re
        add_arg_calls = re.findall(r'add_argument\(\s*"([^"]*)"', cli_code)
        for arg in add_arg_calls:
            if arg:  # Skip empty strings
                assert arg.startswith("--"), f"Found non-flag argument: {arg}"
