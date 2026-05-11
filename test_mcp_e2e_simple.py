#!/usr/bin/env python3
"""MCP Cookie Authentication End-to-End Test

This script tests the complete MCP Cookie authentication workflow:
1. Start MCP server with Cookie auth
2. Generate CLI tool using cli4agent
3. Configure Cookie authentication
4. Test tool calls
5. Verify results
"""

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# Test configuration
PORT = 8767
VALID_SESSION_ID = "test-session-xyz789"
MCP_SERVER_URL = f"http://localhost:{PORT}"
CLI_NAME = "test-mcp-cli"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "mcp_cookie_test"

print("=" * 70)
print("  MCP Cookie Authentication E2E Test")
print("=" * 70)
print(f"[OK] Test directory: {OUTPUT_DIR}")
print(f"[OK] Test Session ID: {VALID_SESSION_ID}")
print()

# ============================================================================
# Step 1: Create MCP Server
# ============================================================================

print("[1/7] Creating MCP server...")

mcp_server_code = r'''#!/usr/bin/env python3
"""Test MCP Server with Cookie Authentication"""

import json
import http.server
import socketserver

PORT = ''' + str(PORT) + r'''
VALID_SESSION_ID = "''' + VALID_SESSION_ID + r'''"

class MCPCookieAuthHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # Silent mode

    def _send_json_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = json.dumps(data, indent=2)
        self.wfile.write(response.encode('utf-8'))

    def _check_cookie_auth(self):
        cookie_header = self.headers.get('Cookie', '')
        if not cookie_header:
            return False, "Missing Cookie header"

        session_id = None
        for part in cookie_header.split(';'):
            part = part.strip()
            if part.startswith('sessionId='):
                session_id = part.split('=', 1)[1].strip()
                break

        if not session_id:
            return False, "Missing sessionId"

        if session_id != VALID_SESSION_ID:
            return False, "Invalid sessionId"

        return True, None

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_json_response({
                'jsonrpc': '2.0', 'id': None,
                'error': {'code': -32700, 'message': 'Empty request'}
            }, 400)
            return

        try:
            post_data = self.rfile.read(content_length)
            request = json.loads(post_data.decode('utf-8'))
        except:
            self._send_json_response({
                'jsonrpc': '2.0', 'id': None,
                'error': {'code': -32700, 'message': 'Parse error'}
            }, 400)
            return

        method = request.get('method', '')
        params = request.get('params', {})
        req_id = request.get('id')

        if method == 'initialize':
            self._send_json_response({
                'jsonrpc': '2.0', 'id': req_id,
                'result': {
                    'protocolVersion': '2024-11-05',
                    'serverInfo': {
                        'name': 'Test MCP Server',
                        'version': '1.0.0'
                    },
                    'capabilities': {'tools': {}}
                }
            })
        elif method == 'tools/list':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'error': {'code': -32001, 'message': error}
                }, 401)
                return

            self._send_json_response({
                'jsonrpc': '2.0', 'id': req_id,
                'result': {
                    'tools': [
                        {
                            'name': 'test_add',
                            'description': 'Add two numbers',
                            'inputSchema': {
                                'type': 'object',
                                'properties': {
                                    'a': {'type': 'number'},
                                    'b': {'type': 'number'}
                                },
                                'required': ['a', 'b']
                            }
                        },
                        {
                            'name': 'test_echo',
                            'description': 'Echo input text',
                            'inputSchema': {
                                'type': 'object',
                                'properties': {
                                    'text': {'type': 'string'}
                                },
                                'required': ['text']
                            }
                        },
                        {
                            'name': 'test_greet',
                            'description': 'Greet by name',
                            'inputSchema': {
                                'type': 'object',
                                'properties': {
                                    'name': {'type': 'string'}
                                },
                                'required': ['name']
                            }
                        }
                    ]
                }
            })
        elif method == 'tools/call':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'error': {'code': -32001, 'message': error}
                }, 401)
                return

            tool_name = params.get('name', '')
            arguments = params.get('arguments', {})

            if tool_name == 'test_add':
                a = arguments.get('a', 0)
                b = arguments.get('b', 0)
                result = a + b
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'result': {
                        'content': [{'type': 'text', 'text': f'{a} + {b} = {result}'}],
                        'isError': False
                    }
                })
            elif tool_name == 'test_echo':
                text = arguments.get('text', '')
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'result': {
                        'content': [{'type': 'text', 'text': f'Echo: {text}'}],
                        'isError': False
                    }
                })
            elif tool_name == 'test_greet':
                name = arguments.get('name', 'World')
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'result': {
                        'content': [{'type': 'text', 'text': f'Hello, {name}!'}],
                        'isError': False
                    }
                })
            else:
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'error': {'code': -32002, 'message': f'Unknown tool: {tool_name}'}
                }, 404)
        else:
            self._send_json_response({
                'jsonrpc': '2.0', 'id': req_id,
                'error': {'code': -32601, 'message': f'Method not found: {method}'}
            }, 404)


def start_server():
    handler = MCPCookieAuthHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    start_server()
'''

# Save server code
server_file = OUTPUT_DIR / "test_mcp_server.py"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
server_file.write_text(mcp_server_code, encoding="utf-8")
print(f"   [OK] Server code created: {server_file}")

# ============================================================================
# Step 2: Start MCP Server (background process)
# ============================================================================

print("\n[2/7] Starting MCP server...")

server_process = subprocess.Popen(
    [sys.executable, str(server_file)],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True
)

time.sleep(3)  # Wait for server to start

# Check if server is running
try:
    import urllib.request
    req = urllib.request.Request(
        f"{MCP_SERVER_URL}/",
        data=b'{"jsonrpc": "2.0", "id": 1, "method": "initialize"}',
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req, timeout=5) as response:
        data = json.loads(response.read().decode())
        if 'result' in data:
            print(f"   [OK] MCP server started: {MCP_SERVER_URL}")
        else:
            print(f"   [FAIL] MCP server failed to start")
            server_process.kill()
            sys.exit(1)
except Exception as e:
    print(f"   [FAIL] Cannot connect to MCP server: {e}")
    server_process.kill()
    sys.exit(1)

# ============================================================================
# Step 3: Generate CLI Tool
# ============================================================================

print("\n[3/7] Generating CLI tool...")

try:
    result = subprocess.run(
        ["cli4agent", "from-mcp", "--mcp-url", MCP_SERVER_URL, "--output", str(OUTPUT_DIR / CLI_NAME)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True
    )
    print(f"   [OK] CLI generated to: {OUTPUT_DIR / CLI_NAME}")
except subprocess.CalledProcessError as e:
    print(f"   [FAIL] CLI generation failed: {e}")
    print(f"   stderr: {e.stderr}")
    server_process.kill()
    sys.exit(1)

# ============================================================================
# Step 4: Install CLI
# ============================================================================

print("\n[4/7] Installing CLI tool...")

cli_dir = OUTPUT_DIR / CLI_NAME
if not cli_dir.exists():
    print(f"   [FAIL] CLI directory does not exist: {cli_dir}")
    server_process.kill()
    sys.exit(1)

try:
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-e", str(cli_dir)],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
        cwd=str(cli_dir)
    )
    print(f"   [OK] CLI installed successfully")
except subprocess.CalledProcessError as e:
    print(f"   [FAIL] CLI installation failed: {e}")
    print(f"   stdout: {e.stdout}")
    print(f"   stderr: {e.stderr}")
    server_process.kill()
    sys.exit(1)

# ============================================================================
# Step 5: Configure Cookie Authentication
# ============================================================================

print("\n[5/7] Configuring Cookie authentication...")

# Create config directory
config_dir = Path.home() / ".config" / CLI_NAME
config_dir.mkdir(parents=True, exist_ok=True)

# Create config file
config_file = config_dir / "config.json"
config_data = {
    "base_url": MCP_SERVER_URL,
    "auth_type": "cookie",
    "auth_token": VALID_SESSION_ID,
    "timeout": 30
}

with open(config_file, 'w', encoding='utf-8') as f:
    json.dump(config_data, f, indent=2, ensure_ascii=False)

print(f"   [OK] Config file created: {config_file}")
print(f"   [INFO] Session ID: {VALID_SESSION_ID}")

# ============================================================================
# Step 6: Test CLI Calls
# ============================================================================

print("\n[6/7] Testing CLI calls...")

def run_cli_command(args):
    """Run CLI command"""
    cmd = [CLI_NAME] + args
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result
    except Exception as e:
        print(f"   [FAIL] Command execution failed: {e}")
        return None

tests_passed = 0
tests_failed = 0

# Test 1: Addition
print("\n   [Test 1/4] test_add (10 + 20)")
result = run_cli_command(["--output", "json", "test-add", "--a", "10", "--b", "20"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'result' in data:
            content = data['result'].get('content', [])
            if content and '30' in content[0].get('text', ''):
                print(f"   [OK] {content[0]['text']}")
                tests_passed += 1
            else:
                print(f"   [FAIL] Incorrect result")
                tests_failed += 1
        else:
            print(f"   [FAIL] Received error response")
            tests_failed += 1
    except json.JSONDecodeError:
        print(f"   [FAIL] JSON parse error")
        tests_failed += 1
else:
    print(f"   [FAIL] Command failed with code {result.returncode if result else 'N/A'}")
    tests_failed += 1

# Test 2: Echo
print("\n   [Test 2/4] test_echo")
result = run_cli_command(["--output", "json", "test-echo", "--text", "Hello MCP!"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'result' in data:
            content = data['result'].get('content', [])
            if content and 'Hello MCP!' in content[0].get('text', ''):
                print(f"   [OK] {content[0]['text']}")
                tests_passed += 1
            else:
                print(f"   [FAIL] Incorrect result")
                tests_failed += 1
        else:
            print(f"   [FAIL] Received error response")
            tests_failed += 1
    except json.JSONDecodeError:
        print(f"   [FAIL] JSON parse error")
        tests_failed += 1
else:
    print(f"   [FAIL] Command failed")
    tests_failed += 1

# Test 3: Greet
print("\n   [Test 3/4] test_greet")
result = run_cli_command(["--output", "json", "test-greet", "--name", "TestUser"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'result' in data:
            content = data['result'].get('content', [])
            if content and 'TestUser' in content[0].get('text', ''):
                print(f"   [OK] {content[0]['text']}")
                tests_passed += 1
            else:
                print(f"   [FAIL] Incorrect result")
                tests_failed += 1
        else:
            print(f"   [FAIL] Received error response")
            tests_failed += 1
    except json.JSONDecodeError:
        print(f"   [FAIL] JSON parse error")
        tests_failed += 1
else:
    print(f"   [FAIL] Command failed")
    tests_failed += 1

# Test 4: Auth failure
print("\n   [Test 4/4] Authentication failure test")
result = run_cli_command(["--auth-token", "invalid-session", "test-add", "--a", "1", "--b", "1"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'error' in data:
            print(f"   [OK] Correctly rejected invalid session")
            print(f"   Error: {data['error'].get('message', 'Unknown')}")
            tests_passed += 1
        else:
            print(f"   [FAIL] Should have returned error")
            tests_failed += 1
    except json.JSONDecodeError:
        if 'Unauthorized' in result.stdout or '401' in result.stdout:
            print(f"   [OK] Correctly rejected invalid session")
            tests_passed += 1
        else:
            print(f"   [FAIL] Unexpected response")
            tests_failed += 1
else:
    print(f"   [OK] Command failed (expected auth error)")
    tests_passed += 1

# ============================================================================
# Step 7: Cleanup and Summary
# ============================================================================

print("\n[7/7] Cleanup and summary...")

# Stop server
server_process.terminate()
server_process.wait(timeout=5)
print("   [OK] MCP server stopped")

# Test results
print("\n" + "=" * 70)
print("  TEST RESULTS")
print("=" * 70)
print(f"   Total tests: {tests_passed + tests_failed}")
print(f"   Passed: {tests_passed}")
print(f"   Failed: {tests_failed}")

if tests_failed == 0:
    print("\n[SUCCESS] All tests passed! MCP Cookie authentication works!")
    print("\n[VERIFICATION RESULTS]:")
    print("   [OK] MCP server supports Cookie authentication")
    print("   [OK] cli4agent successfully generated CLI")
    print("   [OK] Generated CLI supports config file auth")
    print("   [OK] CLI correctly sends Cookie header")
    print("   [OK] MCP server correctly validates Cookie")
    print("   [OK] Tool calls work correctly")
    print("   [OK] Authentication failures handled correctly")
else:
    print(f"\n[WARN] {tests_failed} test(s) failed")
    print("Please check logs and fix issues")

print("\n[FILE LOCATIONS]:")
print(f"   MCP server: {server_file}")
print(f"   Generated CLI: {cli_dir}")
print(f"   Config file: {config_file}")

print("\n[YOU CAN CONTINUE TESTING]:")
print(f"   1. Use CLI: {CLI_NAME} --help")
print(f"   2. View config: cat {config_file}")
print(f"   3. Test tools: {CLI_NAME} test-add --a 5 --b 3")

print("\n" + "=" * 70)

# Exit
sys.exit(0 if tests_failed == 0 else 1)
