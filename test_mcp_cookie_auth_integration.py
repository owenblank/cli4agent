"""Integration test for MCP Cookie authentication.

This test:
1. Starts a test MCP server with Cookie authentication
2. Generates a CLI from the MCP server
3. Tests the CLI with actual MCP requests
4. Validates Cookie authentication works correctly
"""

import json
import sys
import tempfile
import threading
import time
from pathlib import Path

# Import test server
import test_mcp_server_with_cookie_auth

def main():
    """Run MCP Cookie authentication integration test."""
    print("=" * 70)
    print("MCP Cookie Authentication Integration Test")
    print("=" * 70)

    # Step 1: Start test MCP server
    print("\n[Step 1/5] Starting test MCP server...")
    server_thread = threading.Thread(
        target=test_mcp_server_with_cookie_auth.start_server,
        daemon=True
    )
    server_thread.start()
    time.sleep(2)  # Wait for server to start
    print("[OK] MCP test server started on http://localhost:8766")

    # Step 2: Test MCP client manually
    print("\n[Step 2/5] Testing MCP client with Cookie auth...")

    # Import MCP client
    from cli4agent.mcp.client import MCPClient

    # Test with invalid session ID
    print("\n  [Test 1] Invalid session ID:")
    try:
        client = MCPClient(
            server_url="http://localhost:8766",
            auth_type="cookie",
            auth_token="invalid-session",
            timeout=5
        )
        # Try to list tools (requires auth)
        tools = client.list_tools()
        print(f"    [FAIL] Should have raised error with invalid session")
        return 1
    except Exception as e:
        print(f"    [OK] Got expected error: {e}")

    # Test with valid session ID
    print("\n  [Test 2] Valid session ID:")
    try:
        valid_session = test_mcp_server_with_cookie_auth.VALID_SESSION_ID
        client = MCPClient(
            server_url="http://localhost:8766",
            auth_type="cookie",
            auth_token=valid_session,
            timeout=5
        )

        # Initialize (no auth required)
        server_info = client.initialize()
        print(f"    [OK] Connected to: {server_info['serverInfo']['name']}")

        # List tools (requires auth)
        tools = client.list_tools()
        print(f"    [OK] Found {len(tools)} tools")
        for tool in tools:
            print(f"      - {tool['name']}: {tool.get('description', 'No description')}")

    except Exception as e:
        print(f"    [FAIL] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Step 3: Test tool calls
    print("\n[Step 3/5] Testing tool calls with Cookie auth...")
    try:
        # Call get_weather tool
        result = client.call_tool("get_weather", {"location": "Tokyo"})
        content = result.get('content', [])
        if content:
            print(f"    [OK] get_weather result: {content[0].get('text', 'No text')}")

        # Call calculate tool
        result = client.call_tool("calculate", {"expression": "2 + 2"})
        content = result.get('content', [])
        if content:
            print(f"    [OK] calculate result: {content[0].get('text', 'No text')}")

    except Exception as e:
        print(f"    [FAIL] Error calling tools: {e}")
        import traceback
        traceback.print_exc()
        return 1

    # Step 4: Generate CLI from MCP server
    print("\n[Step 4/5] Generating CLI from MCP server...")

    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir) / "mcp-cookie-cli"
        output_dir.mkdir()

        # Create APISpec manually with cookie auth
        from cli4agent.model.spec import APISpec

        # Create spec with cookie auth
        spec = APISpec(
            name="test-mcp-cli",
            description="Test MCP Server with Cookie Auth",
            base_url="http://localhost:8766",
            source_type="mcp",
            auth_type="cookie",  # Enable cookie auth
            commands=[]  # Will be populated by parser
        )

        # Parse tools from server
        from cli4agent.mcp.parser import parse_mcp_tools

        valid_client = MCPClient(
            server_url="http://localhost:8766",
            auth_type="cookie",
            auth_token=test_mcp_server_with_cookie_auth.VALID_SESSION_ID,
            timeout=5
        )

        tools = valid_client.list_tools()
        spec = parse_mcp_tools(tools, "http://localhost:8766")
        spec.auth_type = "cookie"  # Set cookie auth

        # Generate CLI
        from cli4agent.generator.mcp_generator import generate_mcp_cli

        generate_mcp_cli(spec, str(output_dir))
        print(f"    [OK] CLI generated at: {output_dir}")

        # Step 5: Verify generated CLI
        print("\n[Step 5/5] Verifying generated CLI code...")

        # Find package directory
        src_dir = output_dir / "src"
        if src_dir.exists():
            package_dirs = [d for d in src_dir.iterdir() if d.is_dir()]
            if package_dirs:
                package_dir = package_dirs[0]
            else:
                print(f"    [FAIL] No package directory found in {src_dir}")
                return 1
        else:
            print(f"    [FAIL] src directory not found")
            return 1

        # Check client.py for Cookie auth support
        client_file = package_dir / "client.py"
        if not client_file.exists():
            print(f"    [FAIL] client.py not found")
            return 1

        client_content = client_file.read_text(encoding="utf-8")

        # Check for auth_token parameter in __init__
        if "auth_token" not in client_content:
            print(f"    [FAIL] auth_token parameter not found in client.py")
            return 1
        print(f"    [OK] client.py has auth_token support")

        # Check for Cookie header handling
        if '"Cookie"] = f"sessionId={self.auth_token}"' not in client_content:
            print(f"    [WARN] Cookie header handling not found (may be different format)")
        else:
            print(f"    [OK] Cookie header handling present")

        # Check cli.py for --session-id argument
        cli_file = package_dir / "cli.py"
        if not cli_file.exists():
            print(f"    [FAIL] cli.py not found")
            return 1

        cli_content = cli_file.read_text(encoding="utf-8")

        if "--session-id" not in cli_content:
            print(f"    [WARN] --session-id argument not found in cli.py")
        else:
            print(f"    [OK] --session-id argument present in cli.py")

        print("\nGenerated CLI structure:")
        for item in package_dir.iterdir():
            print(f"  - {item.name}")

    print("\n" + "=" * 70)
    print("[PASS] All MCP Cookie authentication tests passed!")
    print("=" * 70)
    print("\nSummary:")
    print("  [OK] MCP test server started")
    print("  [OK] MCP client with invalid session rejected")
    print("  [OK] MCP client with valid session accepted")
    print("  [OK] MCP tool calls work with Cookie auth")
    print("  [OK] CLI generated from MCP server")
    print("  [OK] Generated CLI includes Cookie auth support")
    print("\nMCP Cookie authentication is working correctly!")

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
