#!/usr/bin/env python3
"""完整的 SSE MCP 服务器 - 支持状态管理和响应发送

实现完整的 SSE 协议：
1. 客户端通过 GET /sse 建立 SSE 连接
2. 服务器发送 endpoint 事件
3. 客户端通过 POST 发送 JSON-RPC 请求
4. 服务器通过 SSE 连接发送响应
"""

import json
import http.server
import socketserver
import threading
import time
from datetime import datetime

# 配置
PORT = 49814
VALID_SESSION_ID = "sse-test-session-789"
SERVER_NAME = "Complete SSE MCP Server"

# 全局状态管理
sse_connections = {}  # {client_address: wfile}
pending_responses = {}  # {request_id: response_data}

class CompleteSSEHandler(http.server.BaseHTTPRequestHandler):
    """完整的 SSE 处理器"""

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

            client_addr = self.client_address[0]
            sse_connections[client_addr] = self.wfile

            # 发送 endpoint 事件
            endpoint_url = f"http://localhost:{PORT}/sse"
            try:
                self.wfile.write(b"event: endpoint\n")
                self.wfile.write(f"data: {endpoint_url}\n\n".encode())
                self.wfile.flush()

                print(f"[SSE] Client connected: {client_addr}")

                # 发送心跳并检查待发送的响应
                counter = 0
                while client_addr in sse_connections:
                    time.sleep(1)

                    # 检查是否有待发送的响应
                    if pending_responses:
                        for req_id, response_data in list(pending_responses.items()):
                            try:
                                response_json = json.dumps(response_data)
                                self.wfile.write(f"event: message\n")
                                self.wfile.write(f"data: {response_json}\n\n".encode())
                                self.wfile.flush()
                                del pending_responses[req_id]
                                print(f"[SSE] Sent response for request {req_id}")
                            except Exception as e:
                                print(f"[SSE] Error sending response: {e}")
                                break

                    # 发送心跳
                    try:
                        if counter % 10 == 0:  # 每10秒发送一次心跳
                            self.wfile.write(f": heartbeat {counter}\n\n".encode())
                            self.wfile.flush()
                        counter += 1
                    except:
                        print(f"[SSE] Client disconnected: {client_addr}")
                        break

            except Exception as e:
                print(f"[SSE] Error: {e}")
            finally:
                if client_addr in sse_connections:
                    del sse_connections[client_addr]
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

            print(f"[POST] Received: {method} (ID: {request_id})")

            # 立即返回 204 No Content（响应将通过 SSE 发送）
            self.send_response(204)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()

            # 在后台线程中处理请求和发送响应
            def process_and_respond():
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

                # 等待一小段时间确保SSE连接就绪，然后发送响应
                time.sleep(0.1)

                # 通过SSE发送响应
                if sse_connections:
                    for client_addr, wfile in list(sse_connections.items()):
                        try:
                            response_json = json.dumps(response)
                            wfile.write(f"event: message\n")
                            wfile.write(f"data: {response_json}\n\n".encode())
                            wfile.flush()
                            print(f"[SSE] Sent response for {method} (ID: {request_id})")
                            break
                        except Exception as e:
                            print(f"[SSE] Error sending response: {e}")
                            if client_addr in sse_connections:
                                del sse_connections[client_addr]

            # 启动后台线程处理请求
            threading.Thread(target=process_and_respond, daemon=True).start()

        except Exception as e:
            print(f"[POST] Error: {e}")
            self.send_error(500, str(e))

def start_server():
    """启动完整的 SSE MCP 服务器"""
    print(f"=" * 60)
    print(f"Complete SSE MCP Server")
    print(f"=" * 60)
    print(f"Server URL: http://localhost:{PORT}")
    print(f"SSE Endpoint: http://localhost:{PORT}/sse")
    print(f"Session ID: {VALID_SESSION_ID}")
    print(f"=" * 60)
    print(f"\nServer starting...")
    print(f"Press Ctrl+C to stop.\n")

    # 允许端口重用
    socketserver.TCPServer.allow_reuse_address = True

    with socketserver.TCPServer(("", PORT), CompleteSSEHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")

if __name__ == "__main__":
    start_server()
