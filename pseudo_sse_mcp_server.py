#!/usr/bin/env python3
"""伪 SSE MCP 服务器 - 用于验证 cli4agent SSE 检测和 CLI 生成

这个服务器提供 /sse 端点来触发 SSE 检测，
但实际通过 HTTP POST 响应返回数据（简化实现）。
"""

import json
import http.server
import socketserver
import time

# 配置
PORT = 49815
VALID_SESSION_ID = "pseudo-sse-session-999"
SERVER_NAME = "Pseudo SSE MCP Server"

class PseudoSSEHandler(http.server.BaseHTTPRequestHandler):
    """伪 SSE 处理器"""

    def log_message(self, format, *args):
        """减少日志输出"""
        pass

    def _check_cookie_auth(self):
        """检查 Cookie 认证"""
        cookie_header = self.headers.get('Cookie', '')
        return f'sessionId={VALID_SESSION_ID}' in cookie_header

    def do_GET(self):
        """处理 SSE 连接请求（伪实现）"""
        if self.path == "/sse":
            # 检查认证
            if not self._check_cookie_auth():
                self.send_error(401, "Unauthorized")
                return

            # 发送 endpoint 事件后立即关闭
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'close')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # 发送 endpoint 事件
            endpoint_url = f"http://localhost:{PORT}/sse"
            self.wfile.write(b"event: endpoint\n")
            self.wfile.write(f"data: {endpoint_url}\n\n".encode())
            self.wfile.flush()

            print(f"[GET /sse] Endpoint sent: {endpoint_url}")
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """处理 JSON-RPC POST 请求（直接返回 JSON 响应）"""
        # 检查认证
        if not self._check_cookie_auth():
            self.send_error(401, "Unauthorized")
            return

        # 读取请求
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        try:
            request = json.loads(body)
            request_id = request.get("id", 1)
            method = request.get("method")
            params = request.get("params", {})

            print(f"[POST /sse] {method} (ID: {request_id})")

            # 准备响应
            response = None

            if method == "initialize":
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": {
                        "serverInfo": {
                            "name": SERVER_NAME,
                            "version": "1.0.0"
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
                                "name": "sse_calculate",
                                "description": "SSE: Perform mathematical calculations",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "expression": {
                                            "type": "string",
                                            "description": "Math expression (e.g., '2 + 3')"
                                        }
                                    },
                                    "required": ["expression"]
                                }
                            },
                            {
                                "name": "sse_reverse_text",
                                "description": "SSE: Reverse a string of text",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "text": {
                                            "type": "string",
                                            "description": "Text to reverse"
                                        }
                                    },
                                    "required": ["text"]
                                }
                            },
                            {
                                "name": "sse_echo",
                                "description": "SSE: Echo back input",
                                "inputSchema": {
                                    "type": "object",
                                    "properties": {
                                        "message": {
                                            "type": "string",
                                            "description": "Message to echo"
                                        }
                                    },
                                    "required": ["message"]
                                }
                            }
                        ]
                    }
                }

            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})

                if tool_name == "sse_calculate":
                    expression = arguments.get("expression", "")
                    try:
                        result = eval(expression, {"__builtins__": {}}, {})
                        result_data = {
                            "content": [{"type": "text", "text": f"SSE Calculate: {expression} = {result}"}],
                            "isError": False
                        }
                    except Exception as e:
                        result_data = {
                            "content": [{"type": "text", "text": f"Error: {e}"}],
                            "isError": True
                        }

                elif tool_name == "sse_reverse_text":
                    text = arguments.get("text", "")
                    reversed_text = text[::-1]
                    result_data = {
                        "content": [{"type": "text", "text": f"SSE Reversed: '{reversed_text}'"}],
                        "isError": False
                    }

                elif tool_name == "sse_echo":
                    message = arguments.get("message", "")
                    result_data = {
                        "content": [{"type": "text", "text": f"SSE Echo: {message}"}],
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

            # 发送 JSON 响应
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response).encode('utf-8'))

            print(f"[POST /sse] Response sent for {method}")

        except Exception as e:
            print(f"[POST /sse] Error: {e}")
            self.send_error(500, str(e))

def start_server():
    """启动伪 SSE MCP 服务器"""
    print(f"=" * 60)
    print(f"Pseudo SSE MCP Server")
    print(f"=" * 60)
    print(f"Server URL: http://localhost:{PORT}")
    print(f"SSE Endpoint: http://localhost:{PORT}/sse")
    print(f"Session ID: {VALID_SESSION_ID}")
    print(f"=" * 60)
    print(f"\nNote: This server has /sse endpoint for SSE detection")
    print(f"but uses HTTP POST responses (simplified implementation)")
    print(f"\nServer starting...")
    print(f"Press Ctrl+C to stop.\n")

    # 允许端口重用
    socketserver.TCPServer.allow_reuse_address = True

    with socketserver.TCPServer(("", PORT), PseudoSSEHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    start_server()
