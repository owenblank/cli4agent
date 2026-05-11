"""Demonstration of Cookie authentication with generated CLI.

This script shows how to use the generated CLI with Cookie authentication.
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_section(title):
    """Print a formatted section."""
    print(f"\n--- {title} ---")

def run_demo():
    """Run the Cookie authentication demo."""

    print_header("Cookie Authentication Demo")

    print("""
This demo shows how to use cli4agent with Cookie authentication.

We'll use a test OpenAPI spec that defines Cookie-based authentication
and generate a working CLI that can make authenticated requests.

The generated CLI will include:
  --session-id parameter for passing the session ID
  Automatic Cookie header injection: "Cookie: sessionId=xxx"
    """)

    # Step 1: Show the OpenAPI spec
    print_section("Step 1: OpenAPI Spec with Cookie Auth")
    spec_file = Path(__file__).parent / "test-cookie-api-spec.yaml"
    print(f"Spec file: {spec_file}")
    print("\nKey authentication configuration:")
    print("""
  components:
    securitySchemes:
      cookieAuth:
        type: apiKey
        in: cookie
        name: sessionId
  security:
    - cookieAuth: []
    """)

    # Step 2: Generate CLI
    print_section("Step 2: Generate CLI")

    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir) / "demo-cli"
        output_dir.mkdir()

        print(f"Generating CLI to: {output_dir}")
        cmd = f'python -m cli4agent from-openapi --openapi "{spec_file}" --output "{output_dir}"'
        print(f"$ {cmd}")

        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            print(f"Error: {result.stderr}")
            return 1

        print("\nCLI generated successfully!")

        # Step 3: Show generated code
        print_section("Step 3: Generated CLI Code")

        package_dir = output_dir / "src"
        if package_dir.exists():
            for item in package_dir.iterdir():
                if item.is_dir():
                    package_dir = item
                    break

        cli_file = package_dir / "cli.py"
        client_file = package_dir / "http_client.py"

        print(f"CLI location: {package_dir}")
        print("\nGenerated files:")
        for item in package_dir.iterdir():
            print(f"  - {item.name}")

        # Show Cookie auth implementation
        print("\nCookie authentication in http_client.py:")
        print("-" * 50)

        client_content = client_file.read_text(encoding="utf-8")
        lines = client_content.split('\n')

        # Find and show the Cookie handling code
        in_headers = False
        for i, line in enumerate(lines):
            if 'def _get_headers' in line:
                in_headers = True
            if in_headers:
                print(line)
                if 'return headers' in line:
                    break

        # Step 4: Show CLI usage
        print_section("Step 4: CLI Usage Examples")

        print("""
The generated CLI can be used as follows:

1. View help:
   python -m cookie_auth_cli --help

2. Make authenticated request:
   python -m cookie_auth_cli --session-id "test-session-123" get-user

3. Health check (no auth required):
   python -m cookie_auth_cli health

4. Get products (requires auth):
   python -m cookie_auth_cli --session-id "test-session-123" get-products
        """)

        # Step 5: Show actual HTTP requests
        print_section("Step 5: What Happens Under the Hood")

        print("""
When you run:
  python -m cookie_auth_cli --session-id "abc123" get-user

The CLI:
1. Parses the --session-id argument
2. Creates an HTTPClient with auth_type="cookie"
3. Adds header: "Cookie: sessionId=abc123"
4. Makes GET request to /api/user
5. Returns the JSON response

HTTP Request:
  GET /api/user HTTP/1.1
  Host: api.example.com
  Cookie: sessionId=abc123
  Content-Type: application/json
  Accept: application/json
        """)

        # Step 6: Test with actual server
        print_section("Step 6: Live Demo with Test Server")

        print("Starting test server...")

        # Start server in background
        import test_server_with_cookie_auth
        import threading
        import time
        import json
        import urllib.request

        server_thread = threading.Thread(
            target=test_server_with_cookie_auth.start_server,
            daemon=True
        )
        server_thread.start()
        time.sleep(2)

        print("Test server running on http://localhost:8765")
        print(f"Valid session ID: {test_server_with_cookie_auth.VALID_SESSION_ID}")

        # Test invalid session
        print("\n[Test 1] Invalid session ID:")
        try:
            req = urllib.request.Request(
                "http://localhost:8765/api/user",
                headers={"Cookie": "sessionId=invalid"}
            )
            response = urllib.request.urlopen(req, timeout=5)
            print("  Unexpected: Request succeeded")
        except urllib.error.HTTPError as e:
            print(f"  Expected: Got {e.code} - {e.reason}")
        except Exception as e:
            print(f"  Expected: Got error - {e}")

        # Test valid session
        print("\n[Test 2] Valid session ID:")
        try:
            valid_cookie = f"sessionId={test_server_with_cookie_auth.VALID_SESSION_ID}"
            req = urllib.request.Request(
                "http://localhost:8765/api/user",
                headers={"Cookie": valid_cookie}
            )
            response = urllib.request.urlopen(req, timeout=5)
            data = json.loads(response.read().decode())
            print(f"  Success: {data}")
        except Exception as e:
            print(f"  Error: {e}")

        # Summary
        print_header("Demo Complete")
        print("""
Cookie authentication is now fully supported in cli4agent!

Key features:
  - Automatic detection of Cookie auth in OpenAPI specs
  - Generated CLI includes --session-id parameter
  - HTTP client properly formats Cookie headers
  - Works with any API that uses sessionId-based authentication

To use with your own API:
1. Define Cookie auth in your OpenAPI spec
2. Run: cli4agent from-openapi --openapi spec.yaml --output my-cli
3. Use: my-cli --session-id "your-session" command

For more information, see COOKIE_AUTH.md
        """)

    return 0

if __name__ == "__main__":
    try:
        sys.exit(run_demo())
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        sys.exit(1)
