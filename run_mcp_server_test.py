#!/usr/bin/env python3
"""Simple MCP Server with Cookie Authentication - Test Version

Run this script to start a test MCP server that validates Cookie authentication.
Then use cli4agent to generate a CLI tool.
"""

import json
import http.server
import socketserver
import sys

PORT = 8767
VALID_SESSION_ID = "demo-session-abc123"

class MCPCookieAuthHandler(http.server.BaseHTTPRequestHandler):
    """MCP Server Request Handler with Cookie Authentication"""

    def log_message(self, format, *args):
        """Suppress logging"""
        pass

    def _send_json_response(self, data, status=200):
        """Send JSON response"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = json.dumps(data, indent=2)
        self.wfile.write(response.encode('utf-8'))

    def _check_cookie_auth(self):
        """Check Cookie authentication"""
        cookie_header = self.headers.get('Cookie', '')

        if not cookie_header:
            return False, "Missing Cookie header"

        # Parse Cookie header
        session_id = None
        for part in cookie_header.split(';'):
            part = part.strip()
            if part.startswith('sessionId='):
                session_id = part.split('=', 1)[1].strip()
                break

        if not session_id:
            return False, "Missing sessionId in Cookie"

        if session_id != VALID_SESSION_ID:
            return False, f"Invalid sessionId (expected: {VALID_SESSION_ID})"

        return True, None

    def do_POST(self):
        """Handle POST request"""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {'code': -32700, 'message': 'Empty request'}
            }, 400)
            return

        # Read request
        try:
            post_data = self.rfile.read(content_length)
            request = json.loads(post_data.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {'code': -32700, 'message': 'Parse error'}
            }, 400)
            return

        # Extract request info
        method = request.get('method', '')
        params = request.get('params', {})
        req_id = request.get('id')

        # Route to handlers
        if method == 'initialize':
            # Initialize does NOT require authentication
            self._handle_initialize(req_id, params)
        elif method == 'tools/list':
            # tools/list requires authentication
            self._handle_tools_list(req_id)
        elif method == 'tools/call':
            # tools/call requires authentication
            self._handle_tools_call(req_id, params)
        else:
            # Unknown method
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32601, 'message': f'Method not found: {method}'}
            }, 404)

    def _handle_initialize(self, req_id, params):
        """Handle initialize (NO AUTH REQUIRED)"""
        print(f"[MCP] Initialize request received")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'protocolVersion': '2024-11-05',
                'serverInfo': {
                    'name': 'Test MCP Server',
                    'version': '1.0.0',
                    'description': 'MCP Server with Cookie Auth'
                },
                'capabilities': {
                    'tools': {}
                }
            }
        })

    def _handle_tools_list(self, req_id):
        """Handle tools/list (AUTH OPTIONAL for discovery)"""
        # For tool discovery, we allow listing without authentication
        # But tools/call will require authentication
        is_valid, error = self._check_cookie_auth()

        if is_valid:
            print(f"[MCP] tools/list - Auth SUCCESS")
        else:
            print(f"[MCP] tools/list - No auth (discovery mode)")

        # Always return tools list (for discovery)
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'tools': [
                    {
                        'name': 'test_add',
                        'description': 'Add two numbers',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'a': {'type': 'number', 'description': 'First number'},
                                'b': {'type': 'number', 'description': 'Second number'}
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
                                'text': {'type': 'string', 'description': 'Text to echo'}
                            },
                            'required': ['text']
                        }
                    },
                    {
                        'name': 'test_greet',
                        'description': 'Greet a person by name',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'name': {'type': 'string', 'description': 'Person name'}
                            },
                            'required': ['name']
                        }
                    }
                ]
            }
        })

        # Return tools list
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'tools': [
                    {
                        'name': 'test_add',
                        'description': 'Add two numbers',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'a': {'type': 'number', 'description': 'First number'},
                                'b': {'type': 'number', 'description': 'Second number'}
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
                                'text': {'type': 'string', 'description': 'Text to echo'}
                            },
                            'required': ['text']
                        }
                    },
                    {
                        'name': 'test_greet',
                        'description': 'Greet a person by name',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'name': {'type': 'string', 'description': 'Person name'}
                            },
                            'required': ['name']
                        }
                    }
                ]
            }
        })

    def _handle_tools_call(self, req_id, params):
        """Handle tools/call (REQUIRES AUTH)"""
        # Check authentication
        is_valid, error = self._check_cookie_auth()
        if not is_valid:
            print(f"[MCP] tools/call - Auth FAILED: {error}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {
                    'code': -32001,
                    'message': error or 'Authentication failed'
                }
            }, 401)
            return

        tool_name = params.get('name', '')
        arguments = params.get('arguments', {})

        print(f"[MCP] tools/call - Tool: {tool_name}, Args: {arguments}")

        # Route to specific tool
        if tool_name == 'test_add':
            a = arguments.get('a', 0)
            b = arguments.get('b', 0)
            result = a + b
            print(f"[MCP] Result: {a} + {b} = {result}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'content': [
                        {'type': 'text', 'text': f'{a} + {b} = {result}'}
                    ],
                    'isError': False
                }
            })

        elif tool_name == 'test_echo':
            text = arguments.get('text', '')
            print(f"[MCP] Echo: {text}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'content': [
                        {'type': 'text', 'text': f'Echo: {text}'}
                    ],
                    'isError': False
                }
            })

        elif tool_name == 'test_greet':
            name = arguments.get('name', 'World')
            print(f"[MCP] Greet: {name}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'content': [
                        {'type': 'text', 'text': f'Hello, {name}!'}
                    ],
                    'isError': False
                }
            })

        else:
            print(f"[MCP] Unknown tool: {tool_name}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {
                    'code': -32002,
                    'message': f'Unknown tool: {tool_name}'
                }
            }, 404)


def start_server():
    """Start the MCP server"""
    handler = MCPCookieAuthHandler

    print("=" * 60)
    print("MCP Server with Cookie Authentication")
    print("=" * 60)
    print(f"Server URL: http://localhost:{PORT}")
    print(f"Valid Session ID: {VALID_SESSION_ID}")
    print("")
    print("Available Tools:")
    print("  - test_add: Add two numbers")
    print("  - test_echo: Echo input text")
    print("  - test_greet: Greet by name")
    print("")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print("")

    with socketserver.TCPServer(("", PORT), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[MCP] Server stopped")
            httpd.shutdown()


if __name__ == "__main__":
    start_server()
