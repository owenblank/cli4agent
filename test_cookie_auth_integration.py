"""Integration test for Cookie authentication.

This test:
1. Starts a test HTTP server
2. Generates a CLI from OpenAPI spec with Cookie auth
3. Tests the CLI with actual HTTP requests
4. Validates Cookie authentication works correctly
"""

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

# Import test server
import test_server_with_cookie_auth

def run_command(cmd, cwd=None, check=False):
    """Run a shell command and return output."""
    print(f"\n$ {cmd}")
    result = subprocess.run(
        cmd,
        shell=True,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=10
    )

    if result.stdout:
        print(f"STDOUT: {result.stdout}")
    if result.stderr:
        print(f"STDERR: {result.stderr}")

    if check and result.returncode != 0:
        raise subprocess.CalledProcessError(result.returncode, cmd, result.stdout, result.stderr)

    return result

def main():
    """Run integration test."""
    print("=" * 70)
    print("Cookie Authentication Integration Test")
    print("=" * 70)

    # Step 1: Start test server in background
    print("\n[Step 1/6] Starting test server...")
    server_thread = threading.Thread(
        target=test_server_with_cookie_auth.start_server,
        daemon=True
    )
    server_thread.start()
    time.sleep(2)  # Wait for server to start
    print("[OK] Test server started on http://localhost:8765")

    # Step 2: Verify server is running
    print("\n[Step 2/6] Verifying server health...")
    import urllib.request
    try:
        response = urllib.request.urlopen("http://localhost:8765/health", timeout=5)
        data = json.loads(response.read().decode())
        print(f"[OK] Server response: {data}")
    except Exception as e:
        print(f"[FAIL] Server health check failed: {e}")
        return 1

    # Step 3: Generate CLI from OpenAPI spec
    print("\n[Step 3/6] Generating CLI from OpenAPI spec...")
    spec_file = Path(__file__).parent / "test-cookie-api-spec.yaml"

    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir) / "cookie-auth-cli"
        output_dir.mkdir()

        # Generate CLI
        cmd = f"python -m cli4agent from-openapi --openapi {spec_file} --output {output_dir}"
        result = run_command(cmd, check=True)

        if not output_dir.exists():
            print(f"[FAIL] CLI output directory not created: {output_dir}")
            return 1

        print(f"[OK] CLI generated at: {output_dir}")

        # Find package directory
        package_dir = output_dir / "src"
        if package_dir.exists():
            package_dirs = [d for d in package_dir.iterdir() if d.is_dir()]
            if package_dirs:
                package_dir = package_dirs[0]
        else:
            package_dirs = [d for d in output_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]
            if package_dirs:
                package_dir = package_dirs[0]

        print(f"[OK] Package directory: {package_dir}")

        # Step 4: Verify generated CLI has Cookie auth support
        print("\n[Step 4/6] Verifying generated CLI code...")

        # Check cli.py for --session-id argument
        cli_file = package_dir / "cli.py"
        if not cli_file.exists():
            print(f"[FAIL] cli.py not found at {cli_file}")
            return 1

        cli_content = cli_file.read_text(encoding="utf-8")
        if "--session-id" not in cli_content:
            print("[FAIL] --session-id argument not found in CLI")
            return 1
        print("[OK] --session-id argument present")

        # Check http_client.py for Cookie header handling
        client_file = package_dir / "http_client.py"
        if not client_file.exists():
            print(f"[FAIL] http_client.py not found at {client_file}")
            return 1

        client_content = client_file.read_text(encoding="utf-8")
        if '"Cookie"] = f"sessionId={self.auth_token}"' not in client_content:
            print("[FAIL] Cookie header handling not found in HTTP client")
            return 1
        print("[OK] Cookie header handling present")

        # Step 5: Test HTTP client with valid/invalid session IDs
        print("\n[Step 5/6] Testing HTTP client with valid/invalid session IDs...")

        # Import HTTP client directly using exec
        sys.path.insert(0, str(package_dir))
        try:
            # Execute the http_client module to get HTTPClient class
            client_code = client_file.read_text(encoding="utf-8")

            # Create a namespace and execute the code
            client_namespace = {}
            exec(client_code, client_namespace)
            HTTPClient = client_namespace.get('HTTPClient')

            if not HTTPClient:
                print("[FAIL] HTTPClient class not found in http_client.py")
                return 1

            print("[OK] HTTPClient class loaded")

            # Test with invalid session ID
            print("\n  [Test 1] Invalid session ID:")
            client = HTTPClient(
                base_url="http://localhost:8765",
                auth_type="cookie",
                auth_token="invalid-session-id",
                timeout=5
            )
            try:
                result = client.request("GET", "/api/user")
                print(f"    [FAIL] Should have raised error with invalid session")
                return 1
            except Exception as e:
                print(f"    [OK] Got expected error: {e}")

            # Test with valid session ID
            print("\n  [Test 2] Valid session ID:")
            client = HTTPClient(
                base_url="http://localhost:8765",
                auth_type="cookie",
                auth_token="test-session-123",
                timeout=5
            )
            try:
                result = client.request("GET", "/api/user")
                print(f"    [OK] Got result: {result}")
                if result.get('authenticated'):
                    print(f"    [OK] Authentication successful!")
                else:
                    print(f"    [FAIL] Not authenticated")
                    return 1
            except Exception as e:
                print(f"    [FAIL] Unexpected error: {e}")
                return 1

            # Test products endpoint
            print("\n  [Test 3] Products endpoint:")
            try:
                result = client.request("GET", "/api/products")
                print(f"    [OK] Got products: {len(result.get('products', []))} items")
            except Exception as e:
                print(f"    [FAIL] Error: {e}")
                return 1

            # Test health endpoint (no auth required)
            print("\n  [Test 4] Health check (no auth):")
            client_no_auth = HTTPClient(
                base_url="http://localhost:8765",
                auth_type="none",
                timeout=5
            )
            try:
                result = client_no_auth.request("GET", "/health")
                print(f"    [OK] Health check: {result}")
            except Exception as e:
                print(f"    [FAIL] Error: {e}")
                return 1

        except Exception as e:
            print(f"[FAIL] Error during HTTP client tests: {e}")
            import traceback
            traceback.print_exc()
            return 1

    print("\n" + "=" * 70)
    print("[PASS] All integration tests passed!")
    print("=" * 70)
    print("\nSummary:")
    print("  [OK] Test server started")
    print("  [OK] Server health check passed")
    print("  [OK] CLI generated from OpenAPI spec")
    print("  [OK] CLI contains --session-id argument")
    print("  [OK] HTTP client handles Cookie headers")
    print("  [OK] Invalid session ID rejected")
    print("  [OK] Valid session ID accepted")
    print("  [OK] Authenticated requests work")
    print("\nCookie authentication is working correctly!")

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
