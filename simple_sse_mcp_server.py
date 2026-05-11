#!/usr/bin/env python3
"""简化的 SSE MCP 服务器 - 用于验证 cli4agent 的 SSE 支持

这是一个最小化的 SSE MCP 服务器实现，专门用于测试和验证。
"""

import json
import http.server
import socketserver
import threading
import time
from datetime import datetime

# 配置
PORT = 49813
VALID_SESSION_ID = "sse-test-session-456"
SERVER_NAME = "Simple SSE MCP Server"

# 存储活跃的 SSE 连接
active_sse_connections = []

class SimpleSSEHandler(http.server.BaseHTTPRequestHandler):
    """简化的 SSE 处理器"""

    def log_message(self, format, *args):
        """减少日志输出"""
        pass

    def _check_cookie_auth(self):
        """检查 Cookie 认证"""
        cookie_header = self.headers.get('Cookie', '')
        if f'sessionId={VALID_SESSION_ID}' in cookie_header:
            return True
        return False

    def do_GET(self):
        """处理 SSE 连接请求"""
        if self.path == "/sse":
            # 检查认证
            if not self._check_cookie_auth():
                self.send_error(401, "Unauthorized")
                return

            # 设置 SSE 头
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # 发送 endpoint 事件（告诉客户端往哪里发送请求）
            endpoint_url = f"http://localhost:{PORT}/sse"
            try:
                self.wfile.write(b"event: endpoint\n")
                self.wfile.write(f"data: {endpoint_url}\n\n".encode())
                self.wfile.flush()

                print(f"[SSE] Client connected, endpoint sent: {endpoint_url}")

                # 发送心跳保持连接
                counter = 0
                while True:
                    time.sleep(10)
                    try:
                        self.wfile.write(f": heartbeat {counter}\n\n".encode())
                        self.wfile.flush()
                        counter += 1
                    except:
                        print(f"[SSE] Client disconnected")
                        break
            except Exception as e:
                print(f"[SSE] Error: {e}")
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """处理 JSON-RPC POST 请求"""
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

            # 立即返回 204 No Content（SSE 协议要求）
            # 实际响应将通过 SSE 连接发送
            self.send_response(204)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # 准备响应数据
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
                                "name": "calculate",
                                "description": "Perform mathematical calculations",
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
                                "name": "reverse_text",
                                "description": "Reverse a string",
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
                            }
                        ]
                    }
                }

            elif method == "tools/call":
                tool_name = params.get("name")
                arguments = params.get("arguments", {})

                if tool_name == "calculate":
                    expression = arguments.get("expression", "")
                    try:
                        result = eval(expression, {"__builtins__": {}}, {})
                        result_data = {
                            "content": [{"type": "text", "text": f"{expression} = {result}"}],
                            "isError": False
                        }
                    except Exception as e:
                        result_data = {
                            "content": [{"type": "text", "text": f"Error: {e}"}],
                            "isError": True
                        }

                elif tool_name == "reverse_text":
                    text = arguments.get("text", "")
                    reversed_text = text[::-1]
                    result_data = {
                        "content": [{"type": "text", "text": f"Reversed: '{reversed_text}'"}],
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

            # 记录响应（在实际SSE实现中，这里会通过SSE连接发送）
            print(f"[POST] {method} - Request ID: {request_id}")

        except Exception as e:
            print(f"[POST] Error: {e}")

def start_server():
    """启动 SSE MCP 服务器"""
    print(f"=" * 60)
    print(f"Simple SSE MCP Server")
    print(f"=" * 60)
    print(f"Server URL: http://localhost:{PORT}")
    print(f"SSE Endpoint: http://localhost:{PORT}/sse")
    print(f"Session ID: {VALID_SESSION_ID}")
    print(f"=" * 60)
    print(f"\nServer starting...")
    print(f"Press Ctrl+C to stop.\n")

    # 允许端口重用
    socketserver.TCPServer.allow_reuse_address = True

    with socketserver.TCPServer(("", PORT), SimpleSSEHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    start_server()
