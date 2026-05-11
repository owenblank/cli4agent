"""End-to-end test for Cookie authentication CLI generation."""

import os
import tempfile
import shutil
from pathlib import Path
from cli4agent.openapi.parser import parse_openapi_dict
from cli4agent.generator.openapi_generator import generate_openapi_cli

# Test OpenAPI spec with Cookie authentication
spec = {
    "openapi": "3.0.0",
    "info": {
        "title": "Cookie Auth API",
        "version": "1.0.0",
        "description": "API with Cookie authentication"
    },
    "servers": [{"url": "https://api.example.com"}],
    "components": {
        "securitySchemes": {
            "cookieAuth": {
                "type": "apiKey",
                "in": "cookie",
                "name": "sessionId"
            }
        }
    },
    "security": [{"cookieAuth": []}],
    "paths": {
        "/users/{userId}": {
            "get": {
                "operationId": "getUser",
                "summary": "Get user by ID",
                "parameters": [
                    {
                        "name": "userId",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"}
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Success",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "id": {"type": "string"},
                                        "name": {"type": "string"}
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

# Create temp directory
with tempfile.TemporaryDirectory() as tmpdir:
    output_dir = Path(tmpdir)

    # Parse spec
    print("[1/3] Parsing OpenAPI spec...")
    api_spec = parse_openapi_dict(spec)
    print(f"     Auth type: {api_spec.auth_type}")
    assert api_spec.auth_type == "cookie", "Expected cookie auth"
    print("     [OK] Cookie auth detected")

    # Generate CLI
    print("\n[2/3] Generating CLI...")
    generate_openapi_cli(api_spec, str(output_dir))
    print(f"     Output dir: {output_dir}")
    print("     [OK] CLI generated")

    # Check generated files
    print("\n[3/3] Verifying generated files...")

    # First, print the directory structure to debug
    print("     Directory structure:")
    for root, dirs, files in os.walk(output_dir):
        level = root.replace(str(output_dir), '').count(os.sep)
        indent = ' ' * 2 * level
        print(f'     {indent}{os.path.basename(root)}/')
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            print(f'     {subindent}{file}')

    # Find the actual package directory
    # The generator creates: output_dir/src/package_name/
    src_dir = output_dir / "src"
    if src_dir.exists():
        package_dirs = [d for d in src_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
        if not package_dirs:
            raise AssertionError("No package directory found in src/")
        package_dir = package_dirs[0]
    else:
        package_dirs = [d for d in output_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
        if not package_dirs:
            raise AssertionError("No package directory found")
        package_dir = package_dirs[0]

    print(f"\n     Using package dir: {package_dir.name}")

    # Check cli.py (main entry point)
    cli_file = package_dir / "cli.py"
    assert cli_file.exists(), "cli.py not found"
    cli_content = cli_file.read_text(encoding="utf-8")

    # Verify session-id argument is present
    assert "--session-id" in cli_content, "--session-id argument not found in CLI"
    print("     [OK] --session-id argument present in cli.py")

    # Check http_client.py
    client_file = package_dir / "http_client.py"
    assert client_file.exists(), "http_client.py not found"
    client_content = client_file.read_text(encoding="utf-8")

    # Verify cookie header handling
    assert 'Cookie"] = f"sessionId={self.auth_token}"' in client_content, \
        "Cookie header not found in HTTP client"
    print("     [OK] Cookie header handling present in http_client.py")

    # Verify cookie auth type check
    assert 'self.auth_type == "cookie"' in client_content, \
        "Cookie auth type check not found"
    print("     [OK] Cookie auth type check present in http_client.py")

    print("\n[PASS] All end-to-end tests passed!")

import os
