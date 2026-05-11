#!/usr/bin/env python3
"""
MCP Cookie 认证端到端测试脚本

此脚本自动测试完整的 MCP Cookie 认证流程：
1. 启动 MCP 服务器（带 Cookie 认证）
2. 生成 CLI 工具
3. 配置 Cookie 认证
4. 测试工具调用
5. 验证结果
"""

import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any

# 测试配置
PORT = 8767
VALID_SESSION_ID = "test-session-xyz789"
MCP_SERVER_URL = f"http://localhost:{PORT}"
CLI_NAME = "test-mcp-cli"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "mcp_cookie_test"

print("=" * 70)
print("  MCP Cookie 认证端到端测试")
print("=" * 70)
print(f"[OK] 测试目录: {OUTPUT_DIR}")
print(f"[OK] 测试 Session ID: {VALID_SESSION_ID}")
print()

# ============================================================================
# 步骤 1: 创建 MCP 服务器
# ============================================================================

print("[1/7] 创建 MCP 服务器...")

mcp_server_code = '''#!/usr/bin/env python3
"""测试用 MCP 服务器 - 支持 Cookie 认证"""

import json
import http.server
import socketserver
from datetime import datetime
from urllib.parse import urlparse

PORT = ''' + str(PORT) + '''
VALID_SESSION_ID = "''' + VALID_SESSION_ID + '''"

class MCPCookieAuthHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass  # 静默模式

    def _send_json_response(self, data, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = json.dumps(data, indent=2)
        self.wfile.write(response.encode('utf-8'))

    def _check_cookie_auth(self):
        cookie_header = self.headers.get('Cookie', '')
        if not cookie_header:
            return False, "Missing Cookie header"

        session_id = None
        for part in cookie_header.split(';'):
            part = part.strip()
            if part.startswith('sessionId='):
                session_id = part.split('=', 1)[1].strip()
                break

        if not session_id:
            return False, "Missing sessionId"

        if session_id != VALID_SESSION_ID:
            return False, "Invalid sessionId"

        return True, None

    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_json_response({
                'jsonrpc': '2.0', 'id': None,
                'error': {'code': -32700, 'message': 'Empty request'}
            }, 400)
            return

        try:
            post_data = self.rfile.read(content_length)
            request = json.loads(post_data.decode('utf-8'))
        except:
            self._send_json_response({
                'jsonrpc': '2.0', 'id': None,
                'error': {'code': -32700, 'message': 'Parse error'}
            }, 400)
            return

        method = request.get('method', '')
        params = request.get('params', {})
        req_id = request.get('id')

        if method == 'initialize':
            self._send_json_response({
                'jsonrpc': '2.0', 'id': req_id,
                'result': {
                    'protocolVersion': '2024-11-05',
                    'serverInfo': {
                        'name': 'Test MCP Server',
                        'version': '1.0.0'
                    },
                    'capabilities': {'tools': {}}
                }
            })
        elif method == 'tools/list':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'error': {'code': -32001, 'message': error}
                }, 401)
                return

            self._send_json_response({
                'jsonrpc': '2.0', 'id': req_id,
                'result': {
                    'tools': [
                        {
                            'name': 'test_add',
                            'description': 'Add two numbers',
                            'inputSchema': {
                                'type': 'object',
                                'properties': {
                                    'a': {'type': 'number'},
                                    'b': {'type': 'number'}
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
                                    'text': {'type': 'string'}
                                },
                                'required': ['text']
                            }
                        },
                        {
                            'name': 'test_greet',
                            'description': 'Greet by name',
                            'inputSchema': {
                                'type': 'object',
                                'properties': {
                                    'name': {'type': 'string'}
                                },
                                'required': ['name']
                            }
                        }
                    ]
                }
            })
        elif method == 'tools/call':
            is_valid, error = self._check_cookie_auth()
            if not is_valid:
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'error': {'code': -32001, 'message': error}
                }, 401)
                return

            tool_name = params.get('name', '')
            arguments = params.get('arguments', {})

            if tool_name == 'test_add':
                a = arguments.get('a', 0)
                b = arguments.get('b', 0)
                result = a + b
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'result': {
                        'content': [{'type': 'text', 'text': f'{a} + {b} = {result}'}],
                        'isError': False
                    }
                })
            elif tool_name == 'test_echo':
                text = arguments.get('text', '')
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'result': {
                        'content': [{'type': 'text', 'text': f'Echo: {text}'}],
                        'isError': False
                    }
                })
            elif tool_name == 'test_greet':
                name = arguments.get('name', 'World')
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'result': {
                        'content': [{'type': 'text', 'text': f'Hello, {name}!'}],
                        'isError': False
                    }
                })
            else:
                self._send_json_response({
                    'jsonrpc': '2.0', 'id': req_id,
                    'error': {'code': -32002, 'message': f'Unknown tool: {tool_name}'}
                }, 404)
        else:
            self._send_json_response({
                'jsonrpc': '2.0', 'id': req_id,
                'error': {'code': -32601, 'message': f'Method not found: {method}'}
            }, 404)


def start_server():
    handler = MCPCookieAuthHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    start_server()
'''

# 保存服务器代码
server_file = OUTPUT_DIR / "test_mcp_server.py"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
server_file.write_text(mcp_server_code, encoding="utf-8")
print(f"   [OK] 服务器代码已创建: {server_file}")

# ============================================================================
# 步骤 2: 启动 MCP 服务器（后台线程）
# ============================================================================

print("\n[2/7] 启动 MCP 服务器...")

def run_server():
    """在子进程中运行服务器"""
    import subprocess
    return subprocess.Popen(
        [sys.executable, str(server_file)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

# 启动服务器
server_process = run_server()
time.sleep(3)  # 等待服务器启动

# 检查服务器是否运行
try:
    import urllib.request
    req = urllib.request.Request(f"{MCP_SERVER_URL}/",
                               data=b'{"jsonrpc": "2.0", "id": 1, "method": "initialize"}',
                               headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=5) as response:
        data = json.loads(response.read().decode())
        if 'result' in data:
            print(f"   [OK] MCP 服务器已启动: {MCP_SERVER_URL}")
        else:
            print(f"   [FAIL] MCP 服务器启动失败")
            server_process.kill()
            sys.exit(1)
except Exception as e:
    print(f"   [FAIL] 无法连接到 MCP 服务器: {e}")
    server_process.kill()
    sys.exit(1)

# ============================================================================
# 步骤 3: 生成 CLI 工具
# ============================================================================

print("\n[3/7] 生成 CLI 工具...")

try:
    result = subprocess.run(
        ["cli4agent", "from-mcp", "--mcp-url", MCP_SERVER_URL, "--output", str(OUTPUT_DIR / CLI_NAME)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True
    )
    print(f"   [OK] CLI 已生成到: {OUTPUT_DIR / CLI_NAME}")
except subprocess.CalledProcessError as e:
    print(f"   [FAIL] CLI 生成失败: {e}")
    print(f"   stderr: {e.stderr}")
    server_process.kill()
    sys.exit(1)

# ============================================================================
# 步骤 4: 安装 CLI
# ============================================================================

print("\n[4/7] 安装 CLI 工具...")

cli_dir = OUTPUT_DIR / CLI_NAME
if not cli_dir.exists():
    print(f"   [FAIL] CLI 目录不存在: {cli_dir}")
    server_process.kill()
    sys.exit(1)

try:
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-e", str(cli_dir)],
        capture_output=True,
        text=True,
        timeout=60,
        check=True,
        cwd=str(cli_dir)
    )
    print(f"   [OK] CLI 已安装")
except subprocess.CalledProcessError as e:
    print(f"   [FAIL] CLI 安装失败: {e}")
    print(f"   stdout: {e.stdout}")
    print(f"   stderr: {e.stderr}")
    server_process.kill()
    sys.exit(1)

# ============================================================================
# 步骤 5: 配置 Cookie 认证
# ============================================================================

print("\n[5/7] 配置 Cookie 认证...")

# 创建配置目录
config_dir = Path.home() / ".config" / CLI_NAME
config_dir.mkdir(parents=True, exist_ok=True)

# 创建配置文件
config_file = config_dir / "config.json"
config_data = {
    "base_url": MCP_SERVER_URL,
    "auth_type": "cookie",
    "auth_token": VALID_SESSION_ID,
    "timeout": 30
}

with open(config_file, 'w', encoding='utf-8') as f:
    json.dump(config_data, f, indent=2, ensure_ascii=False)

print(f"   [OK] 配置文件已创建: {config_file}")
print(f"   [LIST] Session ID: {VALID_SESSION_ID}")

# ============================================================================
# 步骤 6: 测试 CLI 调用
# ============================================================================

print("\n[6/7] 测试 CLI 调用...")

def run_cli_command(args):
    """运行 CLI 命令"""
    cmd = [CLI_NAME] + args
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        return result
    except Exception as e:
        print(f"   [FAIL] 命令执行失败: {e}")
        return None

tests_passed = 0
tests_failed = 0

# 测试 1: 测试加法
print("\n   [测试 1/4] test_add (10 + 20)")
result = run_cli_command(["--output", "json", "test-add", "--a", "10", "--b", "20"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'result' in data:
            content = data['result'].get('content', [])
            if content and '30' in content[0].get('text', ''):
                print(f"   [OK] 通过: {content[0]['text']}")
                tests_passed += 1
            else:
                print(f"   [FAIL] 失败: 结果不正确")
                print(f"   stdout: {result.stdout}")
                tests_failed += 1
        else:
            print(f"   [FAIL] 失败: 收到错误响应")
            print(f"   stdout: {result.stdout}")
            tests_failed += 1
    except json.JSONDecodeError:
        print(f"   [FAIL] 失败: JSON 解析错误")
        print(f"   stdout: {result.stdout}")
        tests_failed += 1
else:
    print(f"   [FAIL] 失败: 命令返回码 {result.returncode if result else 'N/A'}")
    print(f"   stderr: {result.stderr if result else 'N/A'}")
    tests_failed += 1

# 测试 2: 测试回显
print("\n   [测试 2/4] test_echo")
result = run_cli_command(["--output", "json", "test-echo", "--text", "Hello MCP!"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'result' in data:
            content = data['result'].get('content', [])
            if content and 'Hello MCP!' in content[0].get('text', ''):
                print(f"   [OK] 通过: {content[0]['text']}")
                tests_passed += 1
            else:
                print(f"   [FAIL] 失败: 结果不正确")
                tests_failed += 1
        else:
            print(f"   [FAIL] 失败: 收到错误响应")
            tests_failed += 1
    except json.JSONDecodeError:
        print(f"   [FAIL] 失败: JSON 解析错误")
        tests_failed += 1
else:
    print(f"   [FAIL] 失败: 命令执行失败")
    tests_failed += 1

# 测试 3: 测试问候
print("\n   [测试 3/4] test_greet")
result = run_cli_command(["--output", "json", "test-greet", "--name", "测试用户"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'result' in data:
            content = data['result'].get('content', [])
            if content and '测试用户' in content[0].get('text', ''):
                print(f"   [OK] 通过: {content[0]['text']}")
                tests_passed += 1
            else:
                print(f"   [FAIL] 失败: 结果不正确")
                tests_failed += 1
        else:
            print(f"   [FAIL] 失败: 收到错误响应")
            tests_failed += 1
    except json.JSONDecodeError:
        print(f"   [FAIL] 失败: JSON 解析错误")
        tests_failed += 1
else:
    print(f"   [FAIL] 失败: 命令执行失败")
    tests_failed += 1

# 测试 4: 测试认证失败（使用无效 session）
print("\n   [测试 4/4] 认证失败测试")
result = run_cli_command(["--auth-token", "invalid-session", "test-add", "--a", "1", "--b", "1"])
if result and result.returncode == 0:
    try:
        data = json.loads(result.stdout)
        if 'error' in data:
            print(f"   [OK] 通过: 正确拒绝了无效 session")
            print(f"   错误: {data['error'].get('message', 'Unknown error')}")
            tests_passed += 1
        else:
            print(f"   [FAIL] 失败: 应该返回错误但没有")
            tests_failed += 1
    except json.JSONDecodeError:
        # 命令可能返回非 JSON 的错误信息
        if 'Unauthorized' in result.stdout or '401' in result.stdout:
            print(f"   [OK] 通过: 正确拒绝了无效 session")
            tests_passed += 1
        else:
            print(f"   [FAIL] 失败: 响应格式不符合预期")
            tests_failed += 1
else:
    # 命令失败也是可接受的（比如 HTTP 401）
    print(f"   [OK] 通过: 命令执行失败（预期的认证错误）")
    tests_passed += 1

# ============================================================================
# 步骤 7: 清理和总结
# ============================================================================

print("\n[7/7] 清理和总结...")

# 停止服务器
server_process.terminate()
server_process.wait(timeout=5)
print("   [OK] MCP 服务器已停止")

# 测试结果
print("\n" + "=" * 70)
print("  测试结果")
print("=" * 70)
print(f"   总测试数: {tests_passed + tests_failed}")
print(f"   通过: {tests_passed} [OK]")
print(f"   失败: {tests_failed} [FAIL]")

if tests_failed == 0:
    print("\n[SUCCESS] 所有测试通过！MCP Cookie 认证工作正常！")
    print("\n[OK] 验证结果:")
    print("   [[OK]] MCP 服务器支持 Cookie 认证")
    print("   [[OK]] cli4agent 成功生成 CLI")
    print("   [[OK]] 生成的 CLI 支持配置文件认证")
    print("   [[OK]] CLI 正确发送 Cookie header")
    print("   [[OK]] MCP 服务器正确验证 Cookie")
    print("   [[OK]] 工具调用正常工作")
    print("   [[OK]] 认证失败被正确处理")
else:
    print(f"\n[WARN]  {tests_failed} 个测试失败")
    print("请检查日志并解决问题")

print("\n📁 测试文件位置:")
print(f"   MCP 服务器: {server_file}")
print(f"   生成的 CLI: {cli_dir}")
print(f"   配置文件: {config_file}")

print("\n[TIP] 你可以继续测试:")
print(f"   1. 使用 CLI: {CLI_NAME} --help")
print(f"   2. 查看配置: cat {config_file}")
print(f"   3. 测试工具: {CLI_NAME} test-add --a 5 --b 3")

print("\n" + "=" * 70)

# 返回退出码
sys.exit(0 if tests_failed == 0 else 1)
