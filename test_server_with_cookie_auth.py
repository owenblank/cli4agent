"""Simple HTTP server for testing Cookie authentication.

This server validates Cookie authentication and returns test data.
Run this server before testing the generated CLI.
"""

import json
import http.server
import socketserver
from urllib.parse import urlparse, parse_qs
import threading
import time

PORT = 8765
VALID_SESSION_ID = "test-session-123"

class CookieAuthHandler(http.server.BaseHTTPRequestHandler):
    """HTTP request handler with Cookie authentication."""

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

    def _send_error(self, message, status=401):
        """Send error response."""
        self._send_json_response({
            'error': message,
            'status': status
        }, status)

    def _check_cookie_auth(self):
        """Check if Cookie header contains valid sessionId."""
        cookie_header = self.headers.get('Cookie', '')

        if not cookie_header:
            return False, "Missing Cookie header"

        # Parse Cookie header
        # Expected format: sessionId=xxx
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

    def do_GET(self):
        """Handle GET requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        # Health check endpoint (no auth required)
        if path == '/health':
            self._send_json_response({
                'status': 'ok',
                'message': 'Server is running'
            })
            return

        # Auth test endpoint (requires Cookie auth)
        if path == '/api/user':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
                self._send_error(error or 'Authentication failed')
                return

            self._send_json_response({
                'id': 1,
                'name': 'Test User',
                'email': 'test@example.com',
                'authenticated': True
            })
            return

        # Products endpoint (requires Cookie auth)
        if path == '/api/products':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
                self._send_error(error or 'Authentication failed')
                return

            self._send_json_response({
                'products': [
                    {'id': 1, 'name': 'Product A', 'price': 10.99},
                    {'id': 2, 'name': 'Product B', 'price': 20.99},
                ]
            })
            return

        # 404 for unknown paths
        self._send_json_response({
            'error': 'Not found',
            'path': path
        }, 404)

    def do_POST(self):
        """Handle POST requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path

        # Login endpoint (returns a session ID)
        if path == '/api/login':
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length > 0:
                post_data = self.rfile.read(content_length)
                try:
                    data = json.loads(post_data.decode('utf-8'))
                    username = data.get('username')
                    password = data.get('password')

                    # Simple authentication (accept any credentials)
                    if username and password:
                        self._send_json_response({
                            'message': 'Login successful',
                            'sessionId': VALID_SESSION_ID,
                            'username': username
                        })
                        return
                except json.JSONDecodeError:
                    pass

            self._send_error('Invalid request', 400)
            return

        self._send_json_response({'error': 'Not found'}, 404)


def start_server():
    """Start the test server."""
    handler = CookieAuthHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"[TEST SERVER] Running on http://localhost:{PORT}")
        print(f"[TEST SERVER] Valid session ID: {VALID_SESSION_ID}")
        print(f"[TEST SERVER] Endpoints:")
        print(f"   GET  /health           - Health check (no auth)")
        print(f"   GET  /api/user         - Get user (requires Cookie)")
        print(f"   GET  /api/products     - Get products (requires Cookie)")
        print(f"   POST /api/login        - Login (returns sessionId)")
        print(f"[TEST SERVER] Press Ctrl+C to stop")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n[TEST SERVER] Shutting down...")
            httpd.shutdown()


if __name__ == "__main__":
    start_server()
