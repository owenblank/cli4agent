"""MCP Cookie Authentication Demo.

This script demonstrates how to use MCP servers with Cookie authentication.
"""

import json
import sys
import tempfile
import threading
import time
from pathlib import Path

def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_section(title):
    """Print a formatted section."""
    print(f"\n--- {title} ---")

def main():
    """Run the MCP Cookie authentication demo."""

    print_header("MCP Cookie Authentication Demo")

    print("""
This demo shows how to use MCP (Model Context Protocol) servers
with Cookie-based authentication in cli4agent.

MCP is a protocol for AI tools to expose functionality to agents.
Cookie authentication allows MCP servers to validate requests
using session IDs.
    """)

    # Step 1: Start test MCP server
    print_section("Step 1: Starting Test MCP Server")

    import test_mcp_server_with_cookie_auth

    server_thread = threading.Thread(
        target=test_mcp_server_with_cookie_auth.start_server,
        daemon=True
    )
    server_thread.start()
    time.sleep(2)

    print("Test MCP server running on http://localhost:8766")
    print(f"Valid session ID: {test_mcp_server_with_cookie_auth.VALID_SESSION_ID}")

    # Step 2: Test MCP client with Cookie auth
    print_section("Step 2: Testing MCP Client")

    from cli4agent.mcp.client import MCPClient

    print("\n[Test 1] Invalid session ID:")
    try:
        client = MCPClient(
            server_url="http://localhost:8766",
            auth_type="cookie",
            auth_token="invalid-session",
            timeout=5
        )
        tools = client.list_tools()
        print("  Unexpected: Should have failed")
    except Exception as e:
        print(f"  Expected: {e}")

    print("\n[Test 2] Valid session ID:")
    try:
        client = MCPClient(
            server_url="http://localhost:8766",
            auth_type="cookie",
            auth_token=test_mcp_server_with_cookie_auth.VALID_SESSION_ID,
            timeout=5
        )

        server_info = client.initialize()
        print(f"  Connected: {server_info['serverInfo']['name']}")

        tools = client.list_tools()
        print(f"  Available tools:")
        for tool in tools:
            print(f"    - {tool['name']}: {tool.get('description', 'No desc')}")

    except Exception as e:
        print(f"  Error: {e}")
        return 1

    # Step 3: Test tool calls
    print_section("Step 3: Testing Tool Calls")

    try:
        result = client.call_tool("get_weather", {"location": "Beijing"})
        content = result.get('content', [])
        if content:
            print(f"Weather: {content[0].get('text', 'No text')}")

        result = client.call_tool("calculate", {"expression": "10 * 5"})
        content = result.get('content', [])
        if content:
            print(f"Calculate: {content[0].get('text', 'No text')}")
    except Exception as e:
        print(f"Error: {e}")
        return 1

    # Step 4: Generate CLI
    print_section("Step 4: Generating CLI from MCP Server")

    with tempfile.TemporaryDirectory() as tmpdir:
        output_dir = Path(tmpdir) / "mcp-demo-cli"
        output_dir.mkdir()

        # Create spec with cookie auth
        from cli4agent.model.spec import APISpec
        from cli4agent.mcp.parser import parse_mcp_tools
        from cli4agent.generator.mcp_generator import generate_mcp_cli

        tools = client.list_tools()
        spec = parse_mcp_tools(tools, "http://localhost:8766")
        spec.auth_type = "cookie"

        generate_mcp_cli(spec, str(output_dir))
        print(f"CLI generated at: {output_dir}")

        # Show generated files
        src_dir = output_dir / "src"
        if src_dir.exists():
            for pkg in src_dir.iterdir():
                if pkg.is_dir():
                    print(f"\nGenerated files in {pkg.name}/:")
                    for f in pkg.iterdir():
                        print(f"  - {f.name}")

                    # Show client.py code
                    client_file = pkg / "client.py"
                    if client_file.exists():
                        print("\nClient code (Cookie auth):")
                        print("-" * 50)
                        content = client_file.read_text(encoding="utf-8")
                        lines = content.split('\n')

                        show = False
                        for i, line in enumerate(lines):
                            if 'def __init__' in line:
                                show = True
                            if show:
                                print(f"  {line}")
                                if 'self._request_id = 0' in line:
                                    # Show a few more lines
                                    for j in range(i+1, min(i+10, len(lines))):
                                        print(f"  {lines[j]}")
                                    break

                    # Show cli.py code
                    cli_file = pkg / "cli.py"
                    if cli_file.exists():
                        print("\nCLI usage (--session-id parameter):")
                        print("-" * 50)
                        content = cli_file.read_text(encoding="utf-8")

                        # Find session-id argument
                        for line in content.split('\n'):
                            if 'session-id' in line.lower():
                                print(f"  {line.strip()}")
                                break

    # Step 5: Usage example
    print_section("Step 5: Using the Generated CLI")

    print("""
After generating the CLI, you can use it as follows:

1. Install the CLI:
   cd mcp-demo-cli
   pip install -e .

2. Make authenticated requests:
   mcp-demo-cli --session-id "your-session-id" get-weather --location Tokyo
   mcp-demo-cli --session-id "your-session-id" calculate --expression "1 + 1"

3. The CLI will automatically add the Cookie header:
   Cookie: sessionId=your-session-id

4. All MCP tools will be available as CLI commands!
    """)

    # Summary
    print_header("Demo Complete")

    print("""
MCP Cookie authentication is fully supported!

Key features:
  - MCP clients can authenticate using Cookie headers
  - Session IDs are passed as: Cookie: sessionId=xxx
  - Generated CLI includes --session-id parameter
  - All MCP tools are accessible as CLI commands
  - Automatic authentication handling

The generated CLI provides:
  - Type-safe command-line interface
  - Automatic Cookie header injection
  - JSON output formatting
  - Error handling for invalid sessions

Use with your own MCP server:
1. Ensure your MCP server validates Cookie headers
2. Generate CLI: cli4agent from-mcp --mcp-url <url> --output my-cli
3. Use: my-cli --session-id "your-session" <tool> <args>
    """)

    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
        sys.exit(1)
