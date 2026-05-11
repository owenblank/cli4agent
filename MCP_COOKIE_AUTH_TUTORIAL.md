# MCP Cookie 认证完整教程

本教程演示如何使用 cli4agent 从 MCP 服务器生成支持 Cookie 认证的 CLI 工具。

## 目录

1. [环境准备](#1-环境准备)
2. [创建测试 MCP 服务器](#2-创建测试-mcp-服务器)
3. [生成 CLI 工具](#3-生成-cli-工具)
4. [使用生成的 CLI](#4-使用生成的-cli)
5. [完整示例](#5-完整示例)
6. [常见问题](#6-常见问题)

---

## 1. 环境准备

### 1.1 安装 cli4agent

```bash
# 克隆项目
git clone https://github.com/yourusername/cli4agent.git
cd cli4agent

# 安装 cli4agent
pip install -e .

# 或使用 uv（推荐）
uv pip install -e .

# 验证安装
cli4agent --version
```

### 1.2 检查 Python 版本

```bash
# 需要 Python 3.12+
python --version

# 或
python3 --version
```

---

## 2. 创建测试 MCP 服务器

### 2.1 创建简单的 MCP 服务器

创建文件 `mcp_server.py`：

```python
"""简单的 MCP 服务器，支持 Cookie 认证。

这是一个用于演示的 MCP 服务器，实现了基本的 Cookie 认证机制。
"""

import json
import http.server
import socketserver
from datetime import datetime
from urllib.parse import urlparse

PORT = 8766
VALID_SESSION_ID = "demo-session-abc123"

class MCPCookieAuthHandler(http.server.BaseHTTPRequestHandler):
    """MCP 服务器请求处理器"""

    def log_message(self, format, *args):
        """自定义日志输出"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")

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

        # 解析 Cookie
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

    def do_OPTIONS(self):
        """处理 OPTIONS 预检请求"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Cookie')
        self.end_headers()

    def do_POST(self):
        """处理 POST 请求（JSON-RPC）"""
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': None,
                'error': {
                    'code': -32700,
                    'message': 'Parse error: Empty request'
                }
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
                'error': {
                    'code': -32700,
                    'message': f'Parse error: {str(e)}'
                }
            }, 400)
            return

        # 提取请求信息
        method = request.get('method', '')
        params = request.get('params', {})
        req_id = request.get('id')

        print(f"\n📥 收到请求: {method}")
        print(f"   Cookie: {self.headers.get('Cookie', '(none)')}")

        # 路由到不同的处理器
        if method == 'initialize':
            self._handle_initialize(req_id, params)
        elif method == 'tools/list':
            self._handle_tools_list(req_id)
        elif method == 'tools/call':
            self._handle_tools_call(req_id, params)
        else:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {
                    'code': -32601,
                    'message': f'Method not found: {method}'
                }
            }, 404)

    def _handle_initialize(self, req_id, params):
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
                    'description': '演示用 MCP 服务器'
                },
                'capabilities': {
                    'tools': {
                        'listChanges': True
                    }
                }
            }
        })

    def _handle_tools_list(self, req_id):
        """处理 tools/list 方法（需要认证）"""
        # 检查认证
        is_valid, error = self._check_cookie_auth()
        if not is_valid:
            print(f"   ❌ 认证失败: {error}")
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {
                    'code': -32001,
                    'message': error or 'Authentication failed'
                }
            }, 401)
            return

        print("   ✅ 认证成功，返回工具列表")

        # 返回可用工具列表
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
                                    'description': '城市名称'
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
                                    'description': '数学表达式，如 "2 + 2" 或 "10 * 5"'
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
                                    'description': '时区，如 Asia/Shanghai',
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
                    }
                ]
            }
        })

    def _handle_tools_call(self, req_id, params):
        """处理 tools/call 方法（需要认证）"""
        # 检查认证
        is_valid, error = self._check_cookie_auth()
        if not is_valid:
            print(f"   ❌ 认证失败: {error}")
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

        print(f"   🔧 调用工具: {tool_name}")
        print(f"   📋 参数: {arguments}")

        # 路由到具体的工具
        if tool_name == 'get_weather':
            self._tool_get_weather(req_id, arguments)
        elif tool_name == 'calculate':
            self._tool_calculate(req_id, arguments)
        elif tool_name == 'get_time':
            self._tool_get_time(req_id, arguments)
        elif tool_name == 'echo':
            self._tool_echo(req_id, arguments)
        else:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {
                    'code': -32002,
                    'message': f'Unknown tool: {tool_name}'
                }
            }, 404)

    def _tool_get_weather(self, req_id, args):
        """天气查询工具"""
        city = args.get('city', '未知')
        unit = args.get('unit', 'celsius')

        # 模拟天气数据
        import random
        temp_c = random.randint(15, 35)

        if unit == 'fahrenheit':
            temp = temp_c * 9/5 + 32
            temp_str = f"{temp}°F"
        else:
            temp_str = f"{temp_c}°C"

        conditions = random.choice(['晴朗', '多云', '阴天', '小雨'])

        result_text = f"{city}当前天气：{conditions}，温度 {temp_str}"

        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [
                    {
                        'type': 'text',
                        'text': result_text
                    }
                ],
                'isError': False
            }
        })

    def _tool_calculate(self, req_id, args):
        """计算工具"""
        expression = args.get('expression', '')

        try:
            # 安全地计算表达式
            result = eval(expression, {"__builtins__": {}}, {})
            result_text = f"{expression} = {result}"

            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'result': {
                    'content': [
                        {
                            'type': 'text',
                            'text': result_text
                        }
                    ],
                    'isError': False
                }
            })
        except Exception as e:
            self._send_json_response({
                'jsonrpc': '2.0',
                'id': req_id,
                'error': {
                    'code': -32002,
                    'message': f'计算错误: {str(e)}'
                }
            })

    def _tool_get_time(self, req_id, args):
        """获取时间工具"""
        timezone = args.get('timezone', 'UTC')

        try:
            import pytz
            tz = pytz.timezone(timezone)
            current_time = datetime.now(tz)
            time_str = current_time.strftime('%Y-%m-%d %H:%M:%S %Z')
        except ImportError:
            # pytz 未安装，使用简单格式
            current_time = datetime.now()
            time_str = current_time.strftime('%Y-%m-%d %H:%M:%S') + f' ({timezone})'

        result_text = f"当前时间 ({timezone}): {time_str}"

        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [
                    {
                        'type': 'text',
                        'text': result_text
                    }
                ],
                'isError': False
            }
        })

    def _tool_echo(self, req_id, args):
        """回显工具"""
        text = args.get('text', '')

        self._send_json_response({
            'jsonrpc': '2.0',
            'id': req_id,
            'result': {
                'content': [
                    {
                        'type': 'text',
                        'text': f"回显: {text}"
                    }
                ],
                'isError': False
            }
        })


def start_server():
    """启动 MCP 服务器"""
    handler = MCPCookieAuthHandler

    print("=" * 60)
    print("🚀 MCP 演示服务器启动")
    print("=" * 60)
    print(f"📍 服务地址: http://localhost:{PORT}")
    print(f"🔑 有效会话ID: {VALID_SESSION_ID}")
    print("")
    print("📋 可用工具:")
    print("   - get_weather:  查询天气")
    print("   - calculate:    数学计算")
    print("   - get_time:     获取时间")
    print("   - echo:         回显文本")
    print("")
    print("按 Ctrl+C 停止服务器")
    print("=" * 60)
    print("")

    with socketserver.TCPServer(("", PORT), handler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\n👋 服务器已停止")
            httpd.shutdown()


if __name__ == "__main__":
    start_server()
```

### 2.2 启动 MCP 服务器

```bash
# 终端 1：启动服务器
python mcp_server.py
```

输出：
```
============================================================
🚀 MCP 演示服务器启动
============================================================
📍 服务地址: http://localhost:8766
🔑 有效会话ID: demo-session-abc123

📋 可用工具:
   - get_weather:  查询天气
   - calculate:    数学计算
   - get_time:     获取时间
   - echo:         回显文本

按 Ctrl+C 停止服务器
============================================================
```

### 2.3 测试服务器连接

```bash
# 终端 2：测试服务器（不使用认证）
curl -X POST http://localhost:8766 \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize"
  }'
```

---

## 3. 生成 CLI 工具

### 3.1 使用 cli4agent 生成 CLI

```bash
# 在另一个终端执行

# 生成 CLI（不指定认证类型）
cli4agent from-mcp \
  --mcp-url http://localhost:8766 \
  --output demo-mcp-cli

# 输出：
# Parsing OpenAPI spec: http://localhost:8766
# Found 4 operations
# Generating CLI to: demo-mcp-cli
# [OK] Generated CLI: demo-mcp-cli
```

### 3.2 查看生成的文件

```bash
cd demo-mcp-cli

# 查看目录结构
tree .  # 或使用 ls -R

# 典型输出：
# .
# ├── pyproject.toml
# ├── README.md
# └── src
#     └── demo_mcp_cli
#         ├── __main__.py
#         ├── client.py      # MCP 客户端
#         ├── cli.py         # CLI 入口
#         ├── config.py      # 配置管理
#         └── utils.py       # 工具函数
```

### 3.3 查看生成的客户端代码

```bash
# 查看 client.py 中的认证支持
cat src/demo_mcp_cli/client.py | grep -A 10 "def __init__"

# 输出类似：
# def __init__(self, server_url: str, auth_type: str = "none", auth_token: str | None = None, timeout: int = 30):
#     """Initialize MCP client.
#
#     Args:
#         server_url: MCP server URL
#         auth_type: Authentication type (none, cookie, bearer, etc.)
#         auth_token: Authentication token
#         timeout: Request timeout in seconds
#     """
#     self.server_url = server_url
#     self.auth_type = auth_type
#     self.auth_token = auth_token
#     ...
```

---

## 4. 使用生成的 CLI

### 4.1 安装生成的 CLI

```bash
# 在 demo-mcp-cli 目录中
cd demo-mcp-cli

# 安装 CLI
pip install -e .

# 或使用 uv（更快）
uv pip install -e .

# 验证安装
demo-mcp-cli --help
```

输出：
```
usage: demo-mcp-cli [-h] [--output {json,pretty}] [--auth-token AUTH_TOKEN]

Demo MCP Server CLI

options:
  -h, --help            show this help message and exit
  --output {json,pretty}
                        Output format (default: json)
  --auth-token AUTH_TOKEN
                        Authentication token

Commands:
  get-weather       Get specified city weather information
  calculate         Perform mathematical calculations
  get-time          Get current time
  echo              Echo input text
```

### 4.2 配置 Cookie 认证

#### 方法 1: 创建配置文件（推荐）

```bash
# 创建配置目录
mkdir -p ~/.config/demo-mcp-cli

# 创建配置文件
cat > ~/.config/demo-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://localhost:8766",
  "auth_type": "cookie",
  "auth_token": "demo-session-abc123",
  "timeout": 30
}
EOF

# 查看配置文件
cat ~/.config/demo-mcp-cli/config.json
```

#### 方法 2: 使用命令行参数

```bash
# 每次调用时指定 session-id
demo-mcp-cli --auth-token "demo-session-abc123" get-weather --city "北京"
```

#### 方法 3: 使用环境变量

```bash
# 设置环境变量
export DEMO_SESSION_ID="demo-session-abc123"

# 使用环境变量
demo-mcp-cli --auth-token "$DEMO_SESSION_ID" get-weather --city "北京"
```

### 4.3 测试 CLI 功能

#### 示例 1: 查询天气

```bash
# 使用配置文件（推荐）
demo-mcp-cli --output pretty get-weather --city "北京"

# 或使用命令行参数
demo-mcp-cli --auth-token "demo-session-abc123" --output pretty get-weather --city "上海"
```

**MCP 服务器日志：**
```
📥 收到请求: tools/list
   Cookie: sessionId=demo-session-abc123
   ✅ 认证成功，返回工具列表

📥 收到请求: tools/call
   Cookie: sessionId=demo-session-abc123
   🔧 调用工具: get_weather
   📋 参数: {'city': '北京', 'unit': 'celsius'}
```

**CLI 输出：**
```json
{
  "content": [
    {
      "type": "text",
      "text": "北京当前天气：晴朗，温度 28°C"
    }
  ],
  "isError": false
}
```

#### 示例 2: 数学计算

```bash
demo-mcp-cli --output pretty calculate --expression "100 + 200"
```

**输出：**
```json
{
  "content": [
    {
      "type": "text",
      "text": "100 + 200 = 300"
    }
  ],
  "isError": false
}
```

#### 示例 3: 获取时间

```bash
demo-mcp-cli --output pretty get-time --timezone "Asia/Shanghai"
```

**输出：**
```json
{
  "content": [
    {
      "type": "text",
      "text": "当前时间 (Asia/Shanghai): 2026-04-29 15:30:45 CST"
    }
  ],
  "isError": false
}
```

#### 示例 4: 回显文本

```bash
demo-mcp-cli --output pretty echo --text "Hello, MCP!"
```

**输出：**
```json
{
  "content": [
    {
      "type": "text",
      "text": "回显: Hello, MCP!"
    }
  ],
  "isError": false
}
```

### 4.4 测试认证失败

```bash
# 使用无效的 session-id
demo-mcp-cli --auth-token "invalid-session" --output pretty get-weather --city "北京"
```

**输出：**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {
    "code": -32001,
    "message": "Invalid sessionId (expected: demo-session-abc123)"
  }
}
```

---

## 5. 完整示例

### 5.1 创建自动化脚本

创建文件 `mcp_demo.sh`：

```bash
#!/bin/bash
# MCP CLI 使用演示脚本

set -e

echo "========================================"
echo "   MCP Cookie 认证演示"
echo "========================================"
echo ""

# 配置
CLI_NAME="demo-mcp-cli"
SESSION_ID="demo-session-abc123"

echo "📋 1. 查询天气"
echo "-----------------------------------"
$CLI_NAME --output pretty get-weather --city "北京"
echo ""

echo "📋 2. 数学计算"
echo "-----------------------------------"
$CLI_NAME --output pretty calculate --expression "2 * 3 + 5"
echo ""

echo "📋 3. 获取当前时间"
echo "-----------------------------------"
$CLI_NAME --output pretty get-time --timezone "Asia/Shanghai"
echo ""

echo "📋 4. 回显文本"
echo "-----------------------------------"
$CLI_NAME --output pretty echo --text "MCP + Cookie = ❤️"
echo ""

echo "✅ 演示完成！"
```

运行脚本：

```bash
chmod +x mcp_demo.sh
./mcp_demo.sh
```

### 5.2 集成到 CI/CD

```yaml
# .github/workflows/mcp-test.yml
name: MCP CLI Test

on: [push]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      mcp-server:
        image: mcp-server:latest
        ports:
          - 8766:8766

    steps:
      - uses: actions/checkout@v2

      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.12'

      - name: Install cli4agent
        run: |
          pip install -e .

      - name: Generate MCP CLI
        run: |
          cli4agent from-mcp \
            --mcp-url http://localhost:8766 \
            --output demo-mcp-cli

      - name: Install CLI
        run: |
          cd demo-mcp-cli
          pip install -e .

      - name: Configure Cookie Auth
        run: |
          mkdir -p ~/.config/demo-mcp-cli
          cat > ~/.config/demo-mcp-cli/config.json << EOF
          {
            "auth_type": "cookie",
            "auth_token": "${{ secrets.SESSION_ID }}"
          }
          EOF

      - name: Test CLI
        run: |
          demo-mcp-cli --output pretty get-weather --city "北京"
          demo-mcp-cli --output pretty calculate --expression "2 + 2"
```

### 5.3 Python 脚本集成

```python
#!/usr/bin/env python3
"""使用生成的 MCP CLI 的 Python 脚本"""

import subprocess
import json
import sys

def call_mcp_tool(tool_name, args, output_format="json"):
    """调用 MCP 工具"""

    # 构建命令
    cmd = ["demo-mcp-cli", "--output", output_format, tool_name]

    # 添加参数
    for key, value in args.items():
        cmd.extend([f"--{key}", str(value)])

    # 执行命令
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )

        # 解析输出
        output = json.loads(result.stdout)

        if 'error' in output:
            print(f"❌ 错误: {output['error']}")
            return None

        return output
    except subprocess.CalledProcessError as e:
        print(f"❌ 命令执行失败: {e}")
        print(f"   stderr: {e.stderr}")
        return None

def main():
    """主函数"""

    print("=" * 50)
    print("  MCP CLI Python 集成示例")
    print("=" * 50)
    print()

    # 示例 1: 查询天气
    print("📍 查询天气")
    result = call_mcp_tool("get-weather", {
        "city": "深圳"
    }, "pretty")

    if result:
        content = result.get('result', {}).get('content', [])
        if content:
            print(f"   {content[0]['text']}")

    print()

    # 示例 2: 数学计算
    print("🔢 数学计算")
    result = call_mcp_tool("calculate", {
        "expression": "123 * 456"
    }, "pretty")

    if result:
        content = result.get('result', {}).get('content', [])
        if content:
            print(f"   {content[0]['text']}")

    print()

    # 示例 3: 批量查询
    print("🌍 批量查询多个城市")
    cities = ["北京", "上海", "广州", "深圳"]

    for city in cities:
        result = call_mcp_tool("get-weather", {"city": city}, "json")
        if result:
            content = result.get('result', {}).get('content', [])
            if content:
                print(f"   {city}: {content[0]['text']}")

    print()
    print("✅ 完成！")

if __name__ == "__main__":
    main()
```

---

## 6. 常见问题

### Q1: 生成 CLI 时如何指定 Cookie 认证？

**A:** cli4agent 从 MCP 服务器生成 CLI 时，目前需要手动配置认证类型：

```bash
# 方法 1: 生成后编辑配置文件
cli4agent from-mcp --mcp-url http://localhost:8766 --output my-cli
cat > ~/.config/my-cli/config.json << EOF
{
  "auth_type": "cookie",
  "auth_token": "your-session-id"
}
EOF

# 方法 2: 每次调用时指定
my-cli --auth-token "your-session-id" tool-name --arg value
```

### Q2: 如何调试认证问题？

**A:** 查看服务器日志和 CLI 错误信息：

```bash
# 1. 启动服务器时查看日志
python mcp_server.py

# 2. 使用 verbose 模式（如果支持）
demo-mcp-cli --verbose get-weather --city "北京"

# 3. 使用 curl 测试
curl -X POST http://localhost:8766 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=demo-session-abc123" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "tools/list"
  }'
```

### Q3: 如何处理会话过期？

**A:** 实现会话刷新机制：

```bash
#!/bin/bash
# refresh_session.sh

# 1. 获取新 session
NEW_SESSION=$(curl -s -X POST http://localhost:8766/login \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "pass"}' \
  | jq -r '.sessionId')

# 2. 更新配置文件
CONFIG_FILE="$HOME/.config/demo-mcp-cli/config.json"
tmp=$(mktemp)

jq --arg sid "$NEW_SESSION" '.auth_token = $sid' "$CONFIG_FILE" > "$tmp"
mv "$tmp" "$CONFIG_FILE"

echo "✅ 会话已更新: $NEW_SESSION"
```

### Q4: 生成的 CLI 可以分发吗？

**A:** 可以，有多种分发方式：

```bash
# 方法 1: 打包为 .pyz
cli4agent from-mcp \
  --mcp-url http://localhost:8766 \
  --output my-cli \
  --pack

# 分发 my-cli.pyz 文件

# 方法 2: 构建 wheel 包
cd my-cli
uv build

# 分发 dist/my-cli-1.0.0-py3-none-any.whl
```

### Q5: 如何在生产环境使用？

**A:** 生产环境最佳实践：

```bash
# 1. 使用配置文件（不要在命令行暴露 token）
cat > ~/.config/my-cli/config.json << EOF
{
  "base_url": "https://mcp-server.production.com",
  "auth_type": "cookie",
  "auth_token": "${PRODUCTION_SESSION_ID}",
  "timeout": 60
}
EOF

chmod 600 ~/.config/my-cli/config.json

# 2. 使用环境变量
export PRODUCTION_SESSION_ID="$(get_secure_session)"

# 3. 在脚本中使用
#!/bin/bash
source ~/.config/my-cli/production.env
my-cli get-weather --city "北京"
```

---

## 附录

### A. 完整的项目结构

```
mcp-cookie-auth-tutorial/
├── mcp_server.py              # MCP 服务器（带 Cookie 认证）
├── mcp_demo.sh                # 演示脚本
├── mcp_integration.py          # Python 集成示例
├── refresh_session.sh          # 会话刷新脚本
└── demo-mcp-cli/              # 生成的 CLI 工具
    ├── pyproject.toml
    ├── README.md
    └── src/
        └── demo_mcp_cli/
            ├── __main__.py
            ├── client.py      # 支持 Cookie 认证
            ├── cli.py
            ├── config.py
            └── utils.py
```

### B. 相关文档

- [README.md](README.md) - 项目主文档
- [USAGE_GUIDE.md](USAGE_GUIDE.md) - 详细使用指南
- [MCP_COOKIE_AUTH_VERIFICATION.md](MCP_COOKIE_AUTH_VERIFICATION.md) - 验证报告

### C. 参考资料

- [Model Context Protocol](https://modelcontextprotocol.io/)
- [OpenAPI 规范](https://swagger.io/specification/)
- [Cookie 认证](COOKIE_AUTH.md)

---

**祝使用愉快！** 🎉

如有问题，请查看相关文档或提交 Issue。
