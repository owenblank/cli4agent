#!/usr/bin/env python3
"""本地 SSE MCP 服务器 - 支持 Cookie 认证

使用 Server-Sent Events (SSE) 传输协议的 MCP 服务器。
用于验证 cli4agent 生成的 CLI 工具对 SSE 的支持。
"""

import json
import http.server
import socketserver
import sys
import threading
import time
from datetime import datetime
from urllib.parse import urlparse, parse_qs

# 配置
PORT = 9879  # 使用不同的端口避免冲突
VALID_SESSION_ID = "local-sse-session-123"
SERVER_NAME = "Local SSE MCP Server"

class LocalSSEMCPServer(http.server.BaseHTTPRequestHandler):
    """本地 SSE MCP 服务器处理器"""

    def log_message(self, format, *args):
        """自定义日志输出"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {format % args}")

    def _send_json_response(self, data, status=200):
        """发送 JSON 响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = json.dumps(data, indent=2, ensure_ascii=False)
        self.wfile.write(response.encode('utf-8'))

    def _check_cookie_auth(self):
        """检查 Cookie 认证"""
        cookie_header = self.headers.get('Cookie', '')

        if not cookie_header:
            return False, "Missing Cookie header"

        # 解析 Cookie header
        session_id = None
        for part in cookie_header.split(';'):
            part = part.strip()
            if part.startswith('sessionId='):
                session_id = part.split('=', 1)[1].strip()
                break

        if not session_id:
            return False, "No sessionId found in Cookie"

        if session_id != VALID_SESSION_ID:
            return False, f"Invalid session ID: {session_id}"

        return True, session_id

    def _get_tools_list(self):
        """获取工具列表"""
        return {
            "jsonrpc": "2.0",
            "id": 1,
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
                                    "description": 'Mathematical expression to evaluate (e.g., "2 + 3", "10 * 5")'
                                }
                            },
                            "required": ["expression"]
                        }
                    },
                    {
                        "name": "reverse_text",
                        "description": "Reverse a string of text",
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
                        "name": "get_current_time",
                        "description": "Get current server time",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "format": {
                                    "type": "string",
                                    "description": "Time format (iso, readable, timestamp)",
                                    "enum": ["iso", "readable", "timestamp"]
                                }
                            }
                        }
                    },
                    {
                        "name": "echo_json",
                        "description": "Echo back the input as JSON",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "data": {
                                    "type": "string",
                                    "description": "Data to echo back"
                                },
                                "repeat": {
                                    "type": "integer",
                                    "description": "Number of times to repeat",
                                    "default": 1
                                }
                            },
                            "required": ["data"]
                        }
                    }
                ]
            }
        }

    def _handle_initialize(self, request_id):
        """处理 initialize 请求"""
        return {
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

    def _handle_tools_list(self, request_id):
        """处理 tools/list 请求"""
        return self._get_tools_list()

    def _handle_tools_call(self, request_id, params):
        """处理 tools/call 请求"""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        result_data = None

        if tool_name == "calculate":
            expression = arguments.get("expression", "")
            try:
                # 安全地评估数学表达式
                result = eval(expression, {"__builtins__": {}}, {})
                result_data = {
                    "content": [
                        {
                            "type": "text",
                            "text": f"{expression} = {result}"
                        }
                    ],
                    "isError": False
                }
            except Exception as e:
                result_data = {
                    "content": [
                        {
                            "type": "text",
                            "text": f"Error evaluating expression: {e}"
                        }
                    ],
                    "isError": True
                }

        elif tool_name == "reverse_text":
            text = arguments.get("text", "")
            reversed_text = text[::-1]
            result_data = {
                "content": [
                    {
                        "type": "text",
                        "text": f"Original: '{text}' | Reversed: '{reversed_text}'"
                    }
                ],
                "isError": False
            }

        elif tool_name == "get_current_time":
            time_format = arguments.get("format", "iso")
            now = datetime.now()

            if time_format == "iso":
                time_str = now.isoformat()
            elif time_format == "readable":
                time_str = now.strftime("%Y-%m-%d %H:%M:%S")
            elif time_format == "timestamp":
                time_str = str(int(now.timestamp()))
            else:
                time_str = now.isoformat()

            result_data = {
                "content": [
                    {
                        "type": "text",
                        "text": f"Current time ({time_format}): {time_str}"
                    }
                ],
                "isError": False
            }

        elif tool_name == "echo_json":
            data = arguments.get("data", "")
            repeat = arguments.get("repeat", 1)
            if repeat is None:
                repeat = 1
            try:
                repeat = int(repeat)
            except (ValueError, TypeError):
                repeat = 1

            echoed_list = [data] * repeat
            result_data = {
                "content": [
                    {
                        "type": "text",
                        "text": f"Echoed {repeat} time(s): {echoed_list}"
                    }
                ],
                "isError": False
            }

        else:
            result_data = {
                "content": [
                    {
                        "type": "text",
                        "text": f"Unknown tool: {tool_name}"
                    }
                ],
                "isError": True
            }

        return {
            "jsonrpc": "2.0",
            "id": request_id,
            "result": result_data
        }

    def do_GET(self):
        """处理 GET 请求 - SSE endpoint"""
        parsed_path = urlparse(self.path)

        if parsed_path.path == "/sse" or parsed_path.path.startswith("/sse"):
            # 检查认证
            auth_valid, auth_result = self._check_cookie_auth()
            if not auth_valid:
                self._send_json_response({
                    "jsonrpc": "2.0",
                    "id": 0,
                    "error": {
                        "code": -32001,
                        "message": f"Authentication failed: {auth_result}"
                    }
                }, status=401)
                return

            # 设置 SSE 响应头
            self.send_response(200)
            self.send_header('Content-Type', 'text/event-stream')
            self.send_header('Cache-Control', 'no-cache')
            self.send_header('Connection', 'keep-alive')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization, Cookie')
            self.end_headers()

            try:
                # 发送 endpoint 事件 - 告诉客户端消息发送的 URL
                # 对于 SSE，客户端通过 POST 发送消息到同一个 URL
                endpoint_url = f"http://localhost:{PORT}/sse"
                self.wfile.write(b"event: endpoint\n")
                self.wfile.write(f"data: {endpoint_url}\n\n".encode())
                self.wfile.flush()

                # 发送连接成功消息
                self.wfile.write(b"event: connected\n")
                self.wfile.write(b"data: Successfully connected to SSE MCP server\n\n")
                self.wfile.flush()

                self.log_message("SSE connection established, endpoint sent")

                # 保持连接活跃，发送心跳
                counter = 0
                while True:
                    time.sleep(15)  # 每15秒发送一次心跳
                    self.wfile.write(f": heartbeat {counter}\n\n".encode())
                    self.wfile.flush()
                    counter += 1
            except (ConnectionResetError, BrokenPipeError):
                self.log_message("SSE client disconnected")
            except Exception as e:
                self.log_message("SSE error: %s", e)

        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """处理 POST 请求 - JSON-RPC (to /sse for SSE transport)"""
        # 检查认证
        auth_valid, auth_result = self._check_cookie_auth()
        if not auth_valid:
            self._send_json_response({
                "jsonrpc": "2.0",
                "id": 0,
                "error": {
                    "code": -32001,
                    "message": f"Authentication failed: {auth_result}"
                }
            }, status=401)
            return

        # 读取请求体
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        try:
            request = json.loads(body)
            self.log_message("Received POST request: %s", request.get("method", "unknown"))

            request_id = request.get("id", 1)
            method = request.get("method")
            params = request.get("params", {})

            response = None

            if method == "initialize":
                response = self._handle_initialize(request_id)

            elif method == "tools/list":
                response = self._handle_tools_list(request_id)

            elif method == "tools/call":
                response = self._handle_tools_call(request_id, params)

            else:
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {method}"
                    }
                }

            # 直接返回 JSON 响应（简化版 SSE）
            self._send_json_response(response)

        except json.JSONDecodeError as e:
            self._send_json_response({
                "jsonrpc": "2.0",
                "id": 0,
                "error": {
                    "code": -32700,
                    "message": f"Parse error: {e}"
                }
            }, status=400)

def run_server():
    """启动 SSE MCP 服务器"""
    with socketserver.TCPServer(("", PORT), LocalSSEMCPServer) as httpd:
        print(f"=" * 60)
        print(f"Local SSE MCP Server")
        print(f"=" * 60)
        print(f"Server URL: http://localhost:{PORT}")
        print(f"SSE Endpoint: http://localhost:{PORT}/sse")
        print(f"Session ID: {VALID_SESSION_ID}")
        print(f"=" * 60)
        print(f"\nServer is running...")
        print(f"Press Ctrl+C to stop.\n")

        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    run_server()
