"""Simple MCP server for testing Cookie authentication.

This server implements the Model Context Protocol (MCP) with Cookie authentication.
Run this server before testing the generated CLI.
"""

import json
import http.server
import socketserver
from urllib.parse import urlparse
import threading

PORT = 8766
VALID_SESSION_ID = "mcp-session-xyz789"

class MCPCookieAuthHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler for MCP server with Cookie authentication."""

    def log_message(self, format, *args):
        """Suppress default logging."""
        pass

    def _send_json_response(self, data, status=200):
        """Send JSON response."""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = json.dumps(data, indent=2)
        self.wfile.write(response.encode('utf-8'))

    def _check_cookie_auth(self):
        """Check if Cookie header contains valid sessionId."""
        cookie_header = self.headers.get('Cookie', '')

        if not cookie_header:
            return False, "Missing Cookie header"

        # Parse Cookie header
        cookie_parts = cookie_header.split(';')
        session_id = None

        for part in cookie_parts:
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
        """Handle POST requests (MCP JSON-RPC)."""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {
                    'code': -32700,
                    'message': 'Parse error'
                }
            }, 400)
            return

        # Read request body
        try:
            post_data = self.rfile.read(content_length)
            request = json.loads(post_data.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {
                    'code': -32700,
                    'message': 'Parse error'
                }
            }, 400)
            return

        # Extract method and params
        method = request.get('method', '')
        params = request.get('params', {})
        req_id = request.get('id')

        # Handle initialize method (no auth required for initialization)
        if method == 'initialize':
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'protocolVersion': '2024-11-05',
                    'serverInfo': {
                        'name': 'Test MCP Server',
                        'version': '1.0.0'
                    },
                    'capabilities': {
                        'tools': {}
                    }
                }
            })
            return

        # Handle tools/list method (requires auth)
        if method == 'tools/list':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
                self._send_json_response({
                    'jsonrpc': '2.0',
                    'id': req_id,
                    'error': {
                        'code': -32001,
                        'message': error or 'Authentication failed'
                    }
                }, 401)
                return

            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'tools': [
                        {
                            'name': 'get_weather',
                            'description': 'Get weather information for a location',
                            'inputSchema': {
                                'type': 'object',
                                'properties': {
                                    'location': {
                                        'type': 'string',
                                        'description': 'City name or location'
                                    }
                                },
                                'required': ['location']
                            }
                        },
                        {
                            'name': 'calculate',
                            'description': 'Perform a calculation',
                            'inputSchema': {
                                'type': 'object',
                                'properties': {
                                    'expression': {
                                        'type': 'string',
                                        'description': 'Mathematical expression to evaluate'
                                    }
                                },
                                'required': ['expression']
                            }
                        }
                    ]
                }
            })
            return

        # Handle tools/call method (requires auth)
        if method == 'tools/call':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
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

            # Handle different tools
            if tool_name == 'get_weather':
                location = arguments.get('location', 'unknown')
                self._send_json_response({
                    'jsonrpc': '2.0',
                    'id': req_id,
                    'result': {
                        'content': [
                            {
                                'type': 'text',
                                'text': f'The weather in {location} is sunny, 22°C'
                            }
                        ]
                    }
                })
                return

            elif tool_name == 'calculate':
                expression = arguments.get('expression', '')
                try:
                    # Safe evaluation of simple math expressions
                    result = eval(expression, {'__builtins__': {}}, {})
                    self._send_json_response({
                        'jsonrpc': '2.0',
                        'id': req_id,
                        'result': {
                            'content': [
                                {
                                    'type': 'text',
                                    'text': f'{expression} = {result}'
                                }
                            ]
                        }
                    })
                    return
                except Exception as e:
                    self._send_json_response({
                        'jsonrpc': '2.0',
                        'id': req_id,
                        'error': {
                            'code': -32002,
                            'message': f'Calculation error: {e}'
                        }
                    })
                    return

        # Unknown method
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'error': {
                'code': -32601,
                'message': f'Method not found: {method}'
            }
        }, 404)


def start_server():
    """Start the MCP test server."""
    handler = MCPCookieAuthHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"[MCP TEST SERVER] Running on http://localhost:{PORT}")
        print(f"[MCP TEST SERVER] Valid session ID: {VALID_SESSION_ID}")
        print(f"[MCP TEST SERVER] Endpoints:")
        print(f"   POST /                - MCP JSON-RPC endpoint")
        print(f"[MCP TEST SERVER] Press Ctrl+C to stop")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[MCP TEST SERVER] Shutting down...")
            httpd.shutdown()


if __name__ == "__main__":
    start_server()
