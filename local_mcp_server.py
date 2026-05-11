#!/usr/bin/env python3
"""本地 MCP 服务器 - 支持 Cookie 认证

用于验证 cli4agent 生成的 CLI 工具。
"""

import json
import http.server
import socketserver
import sys
from datetime import datetime

# 配置
PORT = 9876
VALID_SESSION_ID = "local-test-session-123"
SERVER_NAME = "Local Test MCP Server"

class LocalMCPServer(http.server.BaseHTTPRequestHandler):
    """本地 MCP 服务器处理器"""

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
            return False, "Missing sessionId in Cookie"

        if session_id != VALID_SESSION_ID:
            return False, f"Invalid sessionId (expected: {VALID_SESSION_ID})"

        return True, None

    def do_GET(self):
        """处理 GET 请求 - SSE endpoint"""
        if self.path == "/sse" or self.path.startswith("/sse"):
            # 检查认证
            auth_valid, auth_error = self._check_cookie_auth()
            if not auth_valid:
                self._send_json_response({
                    "jsonrpc": "2.0",
                    "id": 0,
                    "error": {
                        "code": -32001,
                        "message": f"Authentication failed: {auth_error}"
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
                # 发送 endpoint 事件
                endpoint_url = f"http://localhost:{PORT}/sse"
                self.wfile.write(b"event: endpoint\n")
                self.wfile.write(f"data: {endpoint_url}\n\n".encode())
                self.wfile.flush()

                # 发送连接成功消息
                self.wfile.write(b"event: connected\n")
                self.wfile.write(b"data: Successfully connected to SSE MCP server\n\n")
                self.wfile.flush()

                print(f"[SSE] Connection established from {self.client_address[0]}")

                # 保持连接活跃，发送心跳
                counter = 0
                while True:
                    import time
                    time.sleep(15)  # 每15秒发送一次心跳
                    try:
                        self.wfile.write(f": heartbeat {counter}\n\n".encode())
                        self.wfile.flush()
                        counter += 1
                    except (ConnectionResetError, BrokenPipeError):
                        print(f"[SSE] Client disconnected")
                        break
            except Exception as e:
                print(f"[SSE] Error: {e}")
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """处理 POST 请求"""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {'code': -32700, 'message': 'Empty request'}
            }, 400)
            return

        # 读取请求
        try:
            post_data = self.rfile.read(content_length)
            request = json.loads(post_data.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {'code': -32700, 'message': f'Parse error: {str(e)}'}
            }, 400)
            return

        # 提取请求信息
        method = request.get('method', '')
        params = request.get('params', {})
        req_id = request.get('id')

        print(f"--> Request: {method} | ID: {req_id}")

        # 路由到相应的处理器
        if method == 'initialize':
            self._handle_initialize(req_id, params)
        elif method == 'tools/list':
            self._handle_tools_list(req_id)
        elif method == 'tools/call':
            self._handle_tools_call(req_id, params)
        else:
            # 未知方法
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32601, 'message': f'Method not found: {method}'}
            }, 404)

    def _handle_initialize(self, req_id, params):
        """处理 initialize 请求（无需认证）"""
        print("    [INFO] Initialize request (no auth required)")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'protocolVersion': '2024-11-05',
                'serverInfo': {
                    'name': SERVER_NAME,
                    'version': '1.0.0',
                    'description': 'Local MCP Server for testing Cookie authentication'
                },
                'capabilities': {
                    'tools': {}
                }
            }
        })
        print("    [OK] Initialize response sent")

    def _handle_tools_list(self, req_id):
        """处理 tools/list 请求（需要认证）"""
        is_valid, error = self._check_cookie_auth()

        if not is_valid:
            print(f"    [AUTH FAILED] {error}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32001, 'message': error}
            }, 401)
            return

        print("    [AUTH SUCCESS] Cookie validated")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'tools': [
                    {
                        'name': 'calculate',
                        'description': 'Perform mathematical calculations',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'expression': {
                                    'type': 'string',
                                    'description': 'Mathematical expression to evaluate (e.g., "2 + 3", "10 * 5")'
                                }
                            },
                            'required': ['expression']
                        }
                    },
                    {
                        'name': 'reverse_text',
                        'description': 'Reverse a string of text',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'text': {
                                    'type': 'string',
                                    'description': 'Text to reverse'
                                }
                            },
                            'required': ['text']
                        }
                    },
                    {
                        'name': 'get_current_time',
                        'description': 'Get current server time',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'format': {
                                    'type': 'string',
                                    'description': 'Time format (iso, readable, timestamp)',
                                    'enum': ['iso', 'readable', 'timestamp']
                                }
                            },
                            'required': []
                        }
                    },
                    {
                        'name': 'echo_json',
                        'description': 'Echo back the input as JSON',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'data': {
                                    'type': 'string',
                                    'description': 'Data to echo back'
                                },
                                'repeat': {
                                    'type': 'integer',
                                    'description': 'Number of times to repeat'
                                }
                            },
                            'required': ['data']
                        }
                    }
                ]
            }
        })
        print("    [OK] Tools list sent (4 tools available)")

    def _handle_tools_call(self, req_id, params):
        """处理 tools/call 请求（需要认证）"""
        # 检查认证
        is_valid, error = self._check_cookie_auth()
        if not is_valid:
            print(f"    [AUTH FAILED] {error}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32001, 'message': error}
            }, 401)
            return

        tool_name = params.get('name', '')
        arguments = params.get('arguments', {})

        print(f"    [AUTH SUCCESS] Calling tool: {tool_name}")
        print(f"    [INFO] Arguments: {arguments}")

        # 路由到具体的工具处理
        if tool_name == 'calculate':
            self._tool_calculate(req_id, arguments)
        elif tool_name == 'reverse_text':
            self._tool_reverse_text(req_id, arguments)
        elif tool_name == 'get_current_time':
            self._tool_get_current_time(req_id, arguments)
        elif tool_name == 'echo_json':
            self._tool_echo_json(req_id, arguments)
        else:
            print(f"    [ERROR] Unknown tool: {tool_name}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32002, 'message': f'Unknown tool: {tool_name}'}
            }, 404)

    def _tool_calculate(self, req_id, arguments):
        """计算工具"""
        try:
            expression = arguments.get('expression', '')

            # 安全的数学表达式求值
            allowed_chars = set('0123456789+-*/.() ')
            if not all(c in allowed_chars for c in expression):
                raise ValueError("Invalid characters in expression")

            result = eval(expression)

            response_text = f"{expression} = {result}"
            print(f"    [CALCULATE] {response_text}")

            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'content': [{'type': 'text', 'text': response_text}],
                    'isError': False
                }
            })
            print("    [OK] Calculate result sent")

        except Exception as e:
            error_msg = f"Calculation error: {str(e)}"
            print(f"    [ERROR] {error_msg}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'content': [{'type': 'text', 'text': error_msg}],
                    'isError': True
                }
            })

    def _tool_reverse_text(self, req_id, arguments):
        """文本反转工具"""
        text = arguments.get('text', '')
        reversed_text = text[::-1]

        response_text = f"Original: '{text}' | Reversed: '{reversed_text}'"
        print(f"    [REVERSE] {response_text}")

        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [{'type': 'text', 'text': response_text}],
                'isError': False
            }
        })
        print("    [OK] Reverse result sent")

    def _tool_get_current_time(self, req_id, arguments):
        """获取当前时间工具"""
        time_format = arguments.get('format', 'iso')

        if time_format == 'iso':
            time_str = datetime.now().isoformat()
        elif time_format == 'readable':
            time_str = datetime.now().strftime("%Y年%m月%d日 %H:%M:%S")
        elif time_format == 'timestamp':
            time_str = str(int(datetime.now().timestamp()))
        else:
            time_str = datetime.now().isoformat()

        response_text = f"Current time ({time_format}): {time_str}"
        print(f"    [TIME] {response_text}")

        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [{'type': 'text', 'text': response_text}],
                'isError': False
            }
        })
        print("    [OK] Time result sent")

    def _tool_echo_json(self, req_id, arguments):
        """JSON 回显工具"""
        data = arguments.get('data', '')
        repeat = arguments.get('repeat', 1)

        # 确保 repeat 是整数
        if repeat is None:
            repeat = 1
        try:
            repeat = int(repeat)
        except (ValueError, TypeError):
            repeat = 1

        result = [data] * max(1, repeat)  # 确保至少重复一次
        response_text = f"Echoed {repeat} time(s): {result}"

        print(f"    [ECHO] {response_text}")

        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [{'type': 'text', 'text': response_text}],
                'isError': False
            }
        })
        print("    [OK] Echo result sent")


def start_server():
    """启动 MCP 服务器"""
    handler = LocalMCPServer

    print("=" * 80)
    print("  本地 MCP 服务器启动 - Cookie 认证测试")
    print("=" * 80)
    print(f"服务器地址: http://localhost:{PORT}")
    print(f"有效 Session ID: {VALID_SESSION_ID}")
    print()
    print("可用工具:")
    print("  1. calculate - 数学计算 (expression: '2 + 3')")
    print("  2. reverse_text - 文本反转 (text: 'hello')")
    print("  3. get_current_time - 获取当前时间 (format: 'iso')")
    print("  4. echo_json - JSON 回显 (data: 'test', repeat: 3)")
    print()
    print("认证要求:")
    print("  - initialize: 无需认证")
    print("  - tools/list: 需要 Cookie 认证")
    print("  - tools/call: 需要 Cookie 认证")
    print()
    print("按 Ctrl+C 停止服务器")
    print("=" * 80)
    print()

    with socketserver.TCPServer(("", PORT), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print()
            print("=" * 80)
            print("  服务器停止")
            print("=" * 80)


if __name__ == "__main__":
    start_server()