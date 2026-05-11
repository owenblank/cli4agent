#!/usr/bin/env python3
"""
MCP 服务器演示 - 支持 Cookie 认证

这是一个完整的 MCP 服务器实现，支持 Cookie 认证。
运行此脚本后，可以使用 cli4agent 生成 CLI 工具。

使用方法:
    python mcp_server_demo.py

然后在新终端运行:
    cli4agent from-mcp --mcp-url http://localhost:8766 --output demo-mcp-cli
"""

import json
import http.server
import socketserver
from datetime import datetime
from typing import Any, Dict

# 配置
PORT = 8766
VALID_SESSION_ID = "demo-session-abc123"

class MCPCookieAuthHandler(http.server.BaseHTTPRequestHandler):
    """MCP 服务器请求处理器，支持 Cookie 认证"""

    def log_message(self, format, *args):
        """自定义日志格式"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        print(f"[{timestamp}] {format % args}")

    def _send_json_response(self, data: Dict[str, Any], status: int = 200) -> None:
        """发送 JSON 响应"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = json.dumps(data, indent=2, ensure_ascii=False)
        self.wfile.write(response.encode('utf-8'))

    def _check_cookie_auth(self) -> tuple[bool, str | None]:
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

    def do_OPTIONS(self) -> None:
        """处理 OPTIONS 预检请求"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Cookie')
        self.end_headers()

    def do_POST(self) -> None:
        """处理 POST 请求（JSON-RPC）"""
        # 读取请求
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {'code': -32700, 'message': 'Parse error: Empty request'}
            }, 400)
            return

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

        print(f"\n{'='*60}")
        print(f"📥 收到请求: {method}")
        print(f"   Cookie: {self.headers.get('Cookie', '(none)')}")

        # 路由请求
        if method == 'initialize':
            self._handle_initialize(req_id, params)
        elif method == 'tools/list':
            self._handle_tools_list(req_id)
        elif method == 'tools/call':
            self._handle_tools_call(req_id, params)
        else:
            print(f"❌ 未知方法: {method}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32601, 'message': f'Method not found: {method}'}
            }, 404)

    def _handle_initialize(self, req_id: Any, params: Dict) -> None:
        """处理 initialize 方法（无需认证）"""
        print("   ✅ 初始化连接")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'protocolVersion': '2024-11-05',
                'serverInfo': {
                    'name': 'Demo MCP Server',
                    'version': '1.0.0',
                    'description': '演示用 MCP 服务器 - 支持 Cookie 认证'
                },
                'capabilities': {
                    'tools': {'listChanges': True}
                }
            }
        })

    def _handle_tools_list(self, req_id: Any) -> None:
        """处理 tools/list 方法（需要认证）"""
        # 检查认证
        is_valid, error = self._check_cookie_auth()
        if not is_valid:
            print(f"   ❌ 认证失败: {error}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32001, 'message': error or 'Authentication failed'}
            }, 401)
            return

        print("   ✅ 认证成功，返回工具列表")

        # 返回可用工具
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'tools': [
                    {
                        'name': 'get_weather',
                        'description': '获取指定城市的天气信息',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'city': {
                                    'type': 'string',
                                    'description': '城市名称（如：北京、上海、深圳）'
                                },
                                'unit': {
                                    'type': 'string',
                                    'enum': ['celsius', 'fahrenheit'],
                                    'description': '温度单位',
                                    'default': 'celsius'
                                }
                            },
                            'required': ['city']
                        }
                    },
                    {
                        'name': 'calculate',
                        'description': '执行数学计算',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'expression': {
                                    'type': 'string',
                                    'description': '数学表达式（如：2 + 2, 10 * 5）'
                                }
                            },
                            'required': ['expression']
                        }
                    },
                    {
                        'name': 'get_time',
                        'description': '获取当前时间',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'timezone': {
                                    'type': 'string',
                                    'description': '时区（如：Asia/Shanghai, UTC）',
                                    'default': 'UTC'
                                }
                            }
                        }
                    },
                    {
                        'name': 'echo',
                        'description': '回显输入的文本',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'text': {
                                    'type': 'string',
                                    'description': '要回显的文本'
                                }
                            },
                            'required': ['text']
                        }
                    },
                    {
                        'name': 'greet',
                        'description': '生成问候语',
                        'inputSchema': {
                            'type': 'object',
                            'properties': {
                                'name': {
                                    'type': 'string',
                                    'description': '要问候的名字'
                                },
                                'language': {
                                    'type': 'string',
                                    'enum': ['zh', 'en', 'ja'],
                                    'description': '语言',
                                    'default': 'zh'
                                }
                            }
                        }
                    }
                ]
            }
        })

    def _handle_tools_call(self, req_id: Any, params: Dict) -> None:
        """处理 tools/call 方法（需要认证）"""
        # 检查认证
        is_valid, error = self._check_cookie_auth()
        if not is_valid:
            print(f"   ❌ 认证失败: {error}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32001, 'message': error or 'Authentication failed'}
            }, 401)
            return

        tool_name = params.get('name', '')
        arguments = params.get('arguments', {})

        print(f"   🔧 调用工具: {tool_name}")
        print(f"   📋 参数: {json.dumps(arguments, ensure_ascii=False)}")

        # 路由到具体工具
        tool_handlers = {
            'get_weather': self._tool_get_weather,
            'calculate': self._tool_calculate,
            'get_time': self._tool_get_time,
            'echo': self._tool_echo,
            'greet': self._tool_greet,
        }

        handler = tool_handlers.get(tool_name)
        if handler:
            handler(req_id, arguments)
        else:
            print(f"   ❌ 未知工具: {tool_name}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32002, 'message': f'Unknown tool: {tool_name}'}
            }, 404)

    def _tool_get_weather(self, req_id: Any, args: Dict) -> None:
        """天气查询工具"""
        import random
        city = args.get('city', '未知')
        unit = args.get('unit', 'celsius')

        temp_c = random.randint(15, 35)
        if unit == 'fahrenheit':
            temp = temp_c * 9/5 + 32
            temp_str = f"{temp}°F"
        else:
            temp_str = f"{temp_c}°C"

        conditions = random.choice(['晴朗', '多云', '阴天', '小雨'])
        result_text = f"{city}当前天气：{conditions}，温度 {temp_str}"

        print(f"   ✅ 返回结果: {result_text}")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [{'type': 'text', 'text': result_text}],
                'isError': False
            }
        })

    def _tool_calculate(self, req_id: Any, args: Dict) -> None:
        """计算工具"""
        expression = args.get('expression', '')
        try:
            result = eval(expression, {"__builtins__": {}}, {})
            result_text = f"{expression} = {result}"
            print(f"   ✅ 计算结果: {result_text}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'content': [{'type': 'text', 'text': result_text}],
                    'isError': False
                }
            })
        except Exception as e:
            error_msg = f'计算错误: {str(e)}'
            print(f"   ❌ {error_msg}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {'code': -32002, 'message': error_msg}
            })

    def _tool_get_time(self, req_id: Any, args: Dict) -> None:
        """获取时间工具"""
        timezone = args.get('timezone', 'UTC')
        current_time = datetime.now()
        time_str = current_time.strftime('%Y-%m-%d %H:%M:%S')
        result_text = f"当前时间 ({timezone}): {time_str}"

        print(f"   ✅ 返回结果: {result_text}")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [{'type': 'text', 'text': result_text}],
                'isError': False
            }
        })

    def _tool_echo(self, req_id: Any, args: Dict) -> None:
        """回显工具"""
        text = args.get('text', '')
        result_text = f"回显: {text}"

        print(f"   ✅ 返回结果: {result_text}")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [{'type': 'text', 'text': result_text}],
                'isError': False
            }
        })

    def _tool_greet(self, req_id: Any, args: Dict) -> None:
        """问候工具"""
        name = args.get('name', '朋友')
        language = args.get('language', 'zh')

        greetings = {
            'zh': f"你好，{name}！很高兴见到你。",
            'en': f"Hello, {name}! Nice to meet you.",
            'ja': f"こんにちは、{name}！お会いできて嬉しいです。"
        }

        result_text = greetings.get(language, greetings['zh'])
        print(f"   ✅ 返回结果: {result_text}")
        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [{'type': 'text', 'text': result_text}],
                'isError': False
            }
        })


def start_server() -> None:
    """启动 MCP 服务器"""
    handler = MCPCookieAuthHandler

    print("=" * 60)
    print("🚀 MCP Cookie 认证演示服务器")
    print("=" * 60)
    print(f"📍 服务地址: http://localhost:{PORT}")
    print(f"🔑 有效会话ID: {VALID_SESSION_ID}")
    print("")
    print("📋 可用工具:")
    print("   - get_weather:  查询天气")
    print("   - calculate:    数学计算")
    print("   - get_time:     获取时间")
    print("   - echo:         回显文本")
    print("   - greet:        问候语")
    print("")
    print("=" * 60)
    print("📝 使用说明:")
    print("   1. 保持此终端运行")
    print("   2. 在新终端运行以下命令:")
    print(f"      cli4agent from-mcp --mcp-url http://localhost:{PORT} --output demo-mcp-cli")
    print("   3. 安装生成的 CLI:")
    print("      cd demo-mcp-cli && pip install -e .")
    print("   4. 配置 Cookie 认证:")
    print(f"      mkdir -p ~/.config/demo-mcp-cli")
    echo(f'      \'{{"auth_type": "cookie", "auth_token": "{VALID_SESSION_ID}"}}\' > ~/.config/demo-mcp-cli/config.json')
    print("   5. 使用 CLI:")
    print("      demo-mcp-cli --output pretty get-weather --city 北京")
    print("")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    print("")
    print("✅ 服务器启动中...")

    with socketserver.TCPServer(("", PORT), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n👋 服务器已停止")
            httpd.shutdown()


if __name__ == "__main__":
    start_server()
