#!/usr/bin/env python3
"""带认证的 SSE MCP 服务器 - 用于验证 cli4agent 的 SSE 认证支持

这个服务器需要：
1. Cookie 认证 (sessionId)
2. 或 Bearer Token 认证
3. 支持 SSE 传输
"""

import json
import http.server
import socketserver
import threading
import time
from datetime import datetime

# 配置
PORT = 49816
VALID_SESSION_ID = "sse-auth-session-abc123"
VALID_BEARER_TOKEN = "bearer-token-xyz789"
SERVER_NAME = "Authenticated SSE MCP Server"

class AuthenticatedSSEHandler(http.server.BaseHTTPRequestHandler):
    """带认证的 SSE 处理器"""

    def log_message(self, format, *args):
        """减少日志输出"""
        pass

    def _check_cookie_auth(self):
        """检查 Cookie 认证"""
        cookie_header = self.headers.get('Cookie', '')
        if f'sessionId={VALID_SESSION_ID}' in cookie_header:
            return True, "cookie"
        return False, None

    def _check_bearer_auth(self):
        """检查 Bearer 认证"""
        auth_header = self.headers.get('Authorization', '')
        if auth_header.startswith('Bearer '):
            token = auth_header[7:].strip()
            if token == VALID_BEARER_TOKEN:
                return True, "bearer"
        return False, None

    def _check_auth(self):
        """综合检查所有认证方式"""
        # 优先检查 Cookie
        cookie_valid, cookie_type = self._check_cookie_auth()
        if cookie_valid:
            return True, cookie_type

        # 检查 Bearer
        bearer_valid, bearer_type = self._check_bearer_auth()
        if bearer_valid:
            return True, bearer_type

        return False, None

    def do_GET(self):
        """处理 SSE 连接请求"""
        if self.path == "/sse":
            # 检查认证
            auth_valid, auth_type = self._check_auth()
            if not auth_valid:
                self.send_error(401, "Unauthorized: Missing or invalid authentication")
                return

            # 设置 SSE 头
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # 发送 endpoint 事件
            endpoint_url = f"http://localhost:{PORT}/sse"
            try:
                self.wfile.write(b"event: endpoint\n")
                self.wfile.write(f"data: {endpoint_url}\n\n".encode())
                self.wfile.flush()

                print(f"[SSE {auth_type}] Client connected, endpoint sent: {endpoint_url}")

                # 发送心跳保持连接
                counter = 0
                while True:
                    time.sleep(15)
                    try:
                        self.wfile.write(f": heartbeat {counter}\n\n".encode())
                        self.wfile.flush()
                        counter += 1
                    except:
                        print(f"[SSE {auth_type}] Client disconnected")
                        break
            except Exception as e:
                print(f"[SSE {auth_type}] Error: {e}")
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """处理 JSON-RPC POST 请求"""
        # 检查认证
        auth_valid, auth_type = self._check_auth()
        if not auth_valid:
            self.send_error(401, "Unauthorized: Missing or invalid authentication")
            return

        # 读取请求
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        try:
            request = json.loads(body)
            request_id = request.get("id", 1)
            method = request.get("method")
            params = request.get("params", {})

            print(f"[POST {auth_type}] {method} (ID: {request_id})")

            # 立即返回 204 No Content
            self.send_response(204)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # 在后台线程中处理请求和通过 SSE 发送响应
            def process_and_respond():
                response = None

                if method == "initialize":
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "serverInfo": {
                                "name": f"{SERVER_NAME} ({auth_type} auth)",
                                "version": "1.0.0",
                                "authentication": auth_type
                            },
                            "capabilities": {
                                "tools": {}
                            }
                        }
                    }

                elif method == "tools/list":
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": {
                            "tools": [
                                {
                                    "name": "auth_calculate",
                                    "description": f"Calculate with {auth_type} authentication",
                                    "inputSchema": {
                                        "type": "object",
                                        "properties": {
                                            "expression": {
                                                "type": "string",
                                                "description": "Math expression"
                                            }
                                        },
                                        "required": ["expression"]
                                    }
                                },
                                {
                                    "name": "auth_greet",
                                    "description": f"Greet user with {auth_type} authentication",
                                    "inputSchema": {
                                        "type": "object",
                                        "properties": {
                                            "name": {
                                                "type": "string",
                                                "description": "Name to greet"
                                            }
                                        },
                                        "required": ["name"]
                                    }
                                }
                            ]
                        }
                    }

                elif method == "tools/call":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})

                    if tool_name == "auth_calculate":
                        expression = arguments.get("expression", "")
                        try:
                            result = eval(expression, {"__builtins__": {}}, {})
                            result_data = {
                                "content": [{"type": "text", "text": f"[{auth_type}] {expression} = {result}"}],
                                "isError": False
                            }
                        except Exception as e:
                            result_data = {
                                "content": [{"type": "text", "text": f"Error: {e}"}],
                                "isError": True
                            }

                    elif tool_name == "auth_greet":
                        name = arguments.get("name", "Guest")
                        result_data = {
                            "content": [{"type": "text", "text": f"[{auth_type}] Hello, {name}! Authentication successful!"}],
                            "isError": False
                        }

                    else:
                        result_data = {
                            "content": [{"type": "text", "text": f"Unknown tool: {tool_name}"}],
                            "isError": True
                        }

                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "result": result_data
                    }

                else:
                    response = {
                        "jsonrpc": "2.0",
                        "id": request_id,
                        "error": {
                            "code": -32601,
                            "message": f"Method not found: {method}"
                        }
                    }

                # 等待一小段时间确保SSE连接就绪
                time.sleep(0.1)

                # 通过 SSE 发送响应（这里简化处理，直接打印）
                print(f"[POST {auth_type}] Response prepared for {method}: {request_id}")

            # 启动后台线程处理请求
            threading.Thread(target=process_and_respond, daemon=True).start()

        except Exception as e:
            print(f"[POST {auth_type}] Error: {e}")
            self.send_error(500, str(e))

def start_server():
    """启动带认证的 SSE MCP 服务器"""
    print(f"=" * 60)
    print(f"Authenticated SSE MCP Server")
    print(f"=" * 60)
    print(f"Server URL: http://localhost:{PORT}")
    print(f"SSE Endpoint: http://localhost:{PORT}/sse")
    print(f"=" * 60)
    print(f"Authentication Methods:")
    print(f"  1. Cookie: sessionId={VALID_SESSION_ID}")
    print(f"  2. Bearer: {VALID_BEARER_TOKEN}")
    print(f"=" * 60)
    print(f"\nServer starting...")
    print(f"Press Ctrl+C to stop.\n")

    # 允许端口重用
    socketserver.TCPServer.allow_reuse_address = True

    with socketserver.TCPServer(("", PORT), AuthenticatedSSEHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    start_server()
