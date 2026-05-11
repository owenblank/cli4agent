# cli4agent

从 MCP 服务器和 OpenAPI 规范生成独立的 Python CLI 工具。

## 概述

`cli4agent` 是一个 CLI 生成器工具，协助传统应用开发者为 AI Agent 创建命令行接口。它可以从以下来源创建独立的 Python 命令行界面：

- **MCP (Model Context Protocol)** 服务器 - 每个工具变为一个 CLI 子命令
- **OpenAPI/Swagger** 规范 - 每个 API 操作变为一个 CLI 命令

通过将现有的 API 接口转换为标准化的 CLI 工具，传统应用可以轻松地被 AI Agent 调用和集成，实现应用的智能化扩展。

**核心约束**：生成的 CLI 工具仅使用 Python 标准库（无第三方依赖），确保在 Linux、macOS 和 Windows 上的最大可移植性。

## 支持的认证方式

| 认证类型 | OpenAPI 定义 | CLI 参数 | HTTP Header |
|----------|-------------|----------|-------------|
| **Bearer Token** | `type: http, scheme: bearer` | `--auth-token` | `Authorization: Bearer {token}` |
| **Basic Auth** | `type: http, scheme: basic` | `--auth-token` | `Authorization: Basic {token}` |
| **API Key** | `type: apiKey` | `--api-key` | `{name}: {key}` |
| **Cookie** ✨ | `type: apiKey, in: cookie` | `--session-id` | `Cookie: sessionId={token}` |
| **OAuth2** | `type: oauth2` | `--auth-token` | `Authorization: Bearer {token}` |

## 🚀 快速开始

### 1. 安装 cli4agent

```bash
# 从源码安装
git clone https://github.com/yourusername/cli4agent.git
cd cli4agent
pip install -e .

# 或使用 uv（推荐）
uv pip install -e .
```

### 2. 从 OpenAPI 规范生成 CLI

```bash
# 生成 CLI
cli4agent from-openapi --openapi api-spec.yaml --output my-api-cli

# 安装生成的 CLI
cd my-api-cli
pip install -e .

# 使用
my-api-cli --help
```

### 3. 从 MCP 服务器生成 CLI

```bash
# 生成 CLI
cli4agent from-mcp --mcp-url http://mcp-server.com --output my-mcp-cli

# 安装生成的 CLI
cd my-mcp-cli
pip install -e .

# 使用
my-mcp-cli --help
```

## 📖 详细使用指南

### OpenAPI 方式完整流程

#### 步骤 1: 准备 OpenAPI 规范

创建或获取你的 OpenAPI 规范文件（支持 YAML 和 JSON 格式）：

```yaml
# api-spec.yaml
openapi: 3.0.0
info:
  title: 我的 API
  version: 1.0.0
  description: 示例 API
servers:
  - url: https://api.example.com
    description: 生产环境
components:
  securitySchemes:
    # Bearer Token 认证
    bearerAuth:
      type: http
      scheme: bearer
      description: Bearer token 认证

    # Cookie 认证 ✨
    cookieAuth:
      type: apiKey
      in: cookie
      name: sessionId
      description: Cookie 认证

    # API Key 认证
    apiKeyAuth:
      type: apiKey
      in: header
      name: X-API-Key
      description: API Key 认证

  # 全局应用认证（可选）
security:
  - bearerAuth: []
  # 或使用其他认证方式
  # - cookieAuth: []
  # - apiKeyAuth: []

paths:
  /users:
    get:
      operationId: listUsers
      summary: 获取用户列表
      parameters:
        - name: limit
          in: query
          schema:
            type: integer
          description: 返回数量限制
      responses:
        '200':
          description: 成功
          content:
            application/json:
              schema:
                type: array
                items:
                  type: object
                  properties:
                    id:
                      type: integer
                    name:
                      type: string

    post:
      operationId: createUser
      summary: 创建用户
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                name:
                  type: string
                email:
                  type: string
              required:
                - name
                - email
      responses:
        '201':
          description: 创建成功

  /users/{userId}:
    get:
      operationId: getUserById
      summary: 获取用户详情
      parameters:
        - name: userId
          in: path
          required: true
          schema:
            type: integer
          description: 用户 ID
      responses:
        '200':
          description: 成功
```

#### 步骤 2: 生成 CLI

```bash
# 基本生成命令
cli4agent from-openapi \
  --openapi api-spec.yaml \
  --output my-api-cli

# 生成并打包为 .pyz
cli4agent from-openapi \
  --openapi api-spec.yaml \
  --output my-api-cli \
  --pack
```

#### 步骤 3: 安装生成的 CLI

```bash
# 进入生成的目录
cd my-api-cli

# 方法 1: 使用 pip 安装（推荐）
pip install -e .

# 方法 2: 使用 uv 安装（更快）
uv pip install -e .

# 方法 3: 直接使用 pyz 文件（如果使用了 --pack）
./my-api-cli.pyz --help
```

#### 步骤 4: 查看可用命令

```bash
# 查看帮助
my-api-cli --help

# 查看具体命令的帮助
my-api-cli list-users --help
my-api-cli create-user --help
my-api-cli get-user-by-id --help
```

#### 步骤 5: 使用 CLI 命令

##### ⚠️ 重要：命令参数顺序

cli4agent 生成的 CLI 使用 argparse 的子命令解析器，**参数顺序非常重要**：

```bash
# 正确格式
cli-name [全局参数] [子命令] [子命令参数]

# 示例
my-api-cli --auth-token "xxx" --output pretty list-users --limit 10
```

**参数类型说明：**

| 参数类型 | 示例 | 位置 | 说明 |
|---------|------|------|------|
| **全局参数** | `--auth-token`, `--output` | 子命令**之前** | 应用于所有命令 |
| **子命令** | `list-users`, `create-user` | 全局参数**之后** | 要执行的操作 |
| **子命令参数** | `--limit`, `--userId` | 子命令**之后** | 特定于该子命令 |

##### 使用示例

```bash
# 1. Bearer Token 认证 + GET 请求
my-api-cli --auth-token "eyJhbGc..." --output json list-users

# 2. 带查询参数
my-api-cli --auth-token "token" list-users --limit 20 --verbose

# 3. Cookie 认证 ✨
my-api-cli --session-id "abc123xyz" list-users

# 4. POST 请求（展开参数）
my-api-cli --auth-token "token" create-user \
  --name "张三" \
  --email "zhangsan@example.com"

# 5. Path 参数
my-api-cli --auth-token "token" get-user-by-id --userId 123

# 6. 使用 --raw-data 处理复杂 JSON
my-api-cli --auth-token "token" create-user \
  --raw-data '{"name": "李四", "email": "lisi@example.com", "metadata": {"age": 30}}'

# 7. Windows 系统推荐使用 JSON 文件（避免引号问题）
# Windows PowerShell
$request = @{
    name = "王五"
    email = "wangwu@example.com"
} | ConvertTo-Json

$request | Out-File -Encoding UTF8 request.json

my-api-cli --auth-token "token" create-user --raw-data request.json
```

#### 步骤 6: 使用配置文件（生产环境推荐）

```bash
# 查看配置文件位置
# Windows: %APPDATA%\my-api-cli\config.json
# macOS: ~/Library/Application Support/my-api-cli/config.json
# Linux: ~/.config/my-api-cli/config.json

# 创建配置文件
mkdir -p ~/.config/my-api-cli
cat > ~/.config/my-api-cli/config.json << 'EOF'
{
  "base_url": "https://api.example.com",
  "auth_type": "bearer",
  "auth_token": "your-production-token-here",
  "timeout": 30
}
EOF

# 使用配置文件（无需传递认证参数）
my-api-cli list-users --limit 10
```

### MCP 方式完整流程

#### 步骤 1: 准备 MCP 服务器

确保你的 MCP 服务器正在运行并可访问：

```bash
# 检查 MCP 服务器是否运行
curl -X POST http://your-mcp-server.com \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'
```

#### 步骤 2: 生成 CLI（支持认证）✨

```bash
# 基本 MCP 生成命令（无需认证）
cli4agent from-mcp \
  --mcp-url http://your-mcp-server.com \
  --output my-mcp-cli

# MCP 服务器需要认证时 ✨
cli4agent from-mcp \
  --mcp-url http://your-mcp-server.com \
  --auth-type cookie \
  --auth-token your-session-id \
  --output my-mcp-cli

# 支持的认证类型
# --auth-type bearer    # Bearer Token 认证
# --auth-type basic     # Basic Auth 认证
# --auth-type cookie    # Cookie 认证（sessionId）
# --auth-type none      # 无认证（默认）
```

#### 步骤 3: 安装和使用

```bash
# 安装
cd my-mcp-cli
pip install -e .

# 查看可用工具
my-mcp-cli --help

# 调用工具（使用配置文件中的认证）
my-mcp-cli tool-name --arg value

# 或临时覆盖认证参数
my-mcp-cli --session-id "your-session" tool-name --arg value
```

#### MCP 认证配置

```bash
# MCP 服务器通常使用 Cookie 认证
# 创建配置文件
mkdir -p ~/.config/my-mcp-cli
cat > ~/.config/my-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://mcp-server.com",
  "auth_type": "cookie",
  "auth_token": "your-session-id",
  "timeout": 30
}
EOF

# 配置文件位置（不同平台）
# Linux:   ~/.config/my-mcp-cli/config.json
# macOS:   ~/Library/Application Support/my-mcp-cli/config.json
# Windows: %APPDATA%\my-mcp-cli\config.json

# 使用配置文件后，直接调用即可
my-mcp-cli tool-name --arg value
```

#### MCP Cookie 认证完整示例 ✨

```bash
# 1. 启动测试 MCP 服务器（带 Cookie 认证）
python run_mcp_server_test.py
# 服务器启动在 http://localhost:8767
# 有效 Session ID: demo-session-abc123

# 2. 生成 CLI（带 Cookie 认证）
cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token demo-session-abc123 \
  --output test-mcp-cli

# 3. 安装 CLI
cd test-mcp-cli
pip install -e .

# 4. 配置认证（Windows）
mkdir -p "C:\Users\<User>\AppData\Roaming\test_mcp_cli"
echo '{"base_url": "http://localhost:8767", "auth_type": "cookie", "auth_token": "demo-session-abc123", "timeout": 30}' > \
  "C:\Users\<User>\AppData\Roaming\test_mcp_cli\config.json"

# 5. 测试工具调用
test-mcp-cli --output pretty test-add --a 100 --b 200
test-mcp-cli --output pretty test-echo --text "Hello MCP!"
test-mcp-cli --output pretty test-greet --name "张三"

# 6. 验证认证（使用错误的 session ID）
echo '{"auth_token": "wrong-session"}' > config.json
test-mcp-cli test-add --a 1 --b 1
# 返回: Error: HTTP error: 401 Unauthorized
```

### Cookie 认证完整示例 ✨

#### OpenAPI 规范配置

```yaml
# cookie-api.yaml
openapi: 3.0.0
info:
  title: Cookie 认证 API
  version: 1.0.0
servers:
  - url: https://api.example.com
components:
  securitySchemes:
    cookieAuth:
      type: apiKey
      in: cookie
      name: sessionId
      description: Session ID 认证
security:
  - cookieAuth: []
paths:
  /api/user:
    get:
      operationId: getUser
      summary: 获取当前用户
      responses:
        '200':
          description: 成功
```

#### 生成和使用

```bash
# 1. 生成 CLI
cli4agent from-openapi --openapi cookie-api.yaml --output my-api

# 2. 安装
cd my-api
pip install -e .

# 3. 使用 Cookie 认证
my-api --session-id "abc123def456" get-user

# 4. 或使用配置文件
cat > ~/.config/my-api/config.json << 'EOF'
{
  "base_url": "https://api.example.com",
  "auth_type": "cookie",
  "auth_token": "abc123def456",
  "timeout": 30
}
EOF

# 5. 直接调用（无需传递 session-id）
my-api get-user
```

#### HTTP 请求格式

生成的 CLI 会自动添加 Cookie header：

```http
GET /api/user HTTP/1.1
Host: api.example.com
Cookie: sessionId=abc123def456
Content-Type: application/json
Accept: application/json
```

## 🔧 高级功能

### 1. 参数处理

#### 简单参数
```bash
# GET /users?status=active&limit=10
my-cli list-users --status "active" --limit 10
```

#### 嵌套参数（自动展开）
```bash
# POST /orders with {"customer": {"name": "John", "city": "NYC"}}
my-cli create-order --customer_name "John" --customer_city "NYC"
```

#### 数组参数
```bash
# POST /posts with {"tags": ["python", "cli"]}
my-cli create-post --title "My Post" --tags "python" --tags "cli"
```

#### Raw 数据（复杂结构）
```bash
# 复杂嵌套结构
my-cli create-order --raw-data '{
  "customer": {"name": "John"},
  "items": [
    {"productId": 1, "quantity": 2},
    {"productId": 3, "quantity": 1}
  ]
}'
```

### 2. 输出格式

```bash
# JSON 输出（默认）
my-cli list-users

# 美化输出
my-cli --output pretty list-users

# 保存到文件
my-cli --output json list-users > users.json
```

### 3. 配置文件管理

```bash
# 查看配置文件位置
my-cli --help

# 查看当前配置
cat ~/.config/my-cli/config.json

# 更新配置
cat > ~/.config/my-cli/config.json << 'EOF'
{
  "base_url": "https://api.example.com",
  "auth_type": "bearer",
  "auth_token": "your-token",
  "timeout": 30
}
EOF

# 命令行参数会覆盖配置文件
my-cli --auth-token "different-token" list-users
```

### 4. SSL/TLS 配置

```bash
# 默认启用 SSL 验证
my-cli list-users

# 临时禁用 SSL 验证（仅用于测试）
CLI4AGENT_SSL_VERIFY=false my-cli list-users

# Windows PowerShell
$env:CLI4AGENT_SSL_VERIFY="false"
my-cli list-users
```

### 5. 编码处理

cli4agent 自动处理多种文件编码：

- UTF-8（默认）
- GBK/GB2312（中文）
- Latin-1/CP1252（西欧）
- ISO-8859-1

```bash
# 如果自动检测失败，手动转换
iconv -f GBK -t UTF-8 input.yaml > output.yaml
```

## 📦 打包和分发

### 打包为 .pyz 可执行文件

```bash
# 生成时自动打包
cli4agent from-openapi \
  --openapi api-spec.yaml \
  --output my-cli \
  --pack

# 输出：
# - my-cli/         # Python 项目
# - my-cli.pyz      # 独立可执行文件

# 使用 pyz 文件
./my-cli.pyz --help
./my-cli.pyz list-users
```

### 分发生成的 CLI

```bash
# 方法 1: 分发 pyz 文件
cp my-cli.pyz /usr/local/bin/my-cli
chmod +x /usr/local/bin/my-cli
my-cli --help

# 方法 2: 构建 wheel 包
cd my-cli
uv build
pip install dist/my-cli-1.0.0-py3-none-any.whl
```

## 🛠️ 故障排除

### 问题 1: 401 Unauthorized

```bash
# 检查认证类型
cat ~/.config/my-cli/config.json | grep auth_type

# 验证 token
curl -H "Authorization: Bearer your-token" https://api.example.com/users

# 尝试不同的认证方式
my-cli --auth-token "Bearer your-token" list-users
```

### 问题 2: 参数顺序错误

```bash
# ❌ 错误
my-cli list-users --auth-token "token"

# ✅ 正确
my-cli --auth-token "token" list-users
```

### 问题 3: Windows 引号问题

```bash
# ❌ 可能有问题
my-cli create-user --raw-data '{"name": "张三"}'

# ✅ 推荐：使用 JSON 文件
echo '{"name": "张三"}' > request.json
my-cli create-user --raw-data request.json
```

### 问题 4: SSL 证书错误

```bash
# 临时禁用 SSL 验证（仅测试）
CLI4AGENT_SSL_VERIFY=false my-cli list-users
```

### 问题 5: MCP Cookie 认证失败

```bash
# 检查 MCP 服务器是否需要认证
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}'

# 如果返回 401，说明需要认证
# 使用正确的 Cookie 认证
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=your-session-id" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}'

# 检查配置文件
cat ~/.config/my-mcp-cli/config.json
# Windows: cat %APPDATA%\my-mcp-cli\config.json

# 确保配置正确
{
  "base_url": "http://localhost:8767",
  "auth_type": "cookie",
  "auth_token": "demo-session-abc123",
  "timeout": 30
}
```

### 问题 6: MCP CLI 生成失败

```bash
# 如果生成时出现 "Unauthorized" 错误
# 检查是否传递了认证参数
cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token your-session-id \
  --output my-mcp-cli

# 如果 MCP 服务器不允许 tools/list 认证
# 需要服务器端配置允许工具发现
```

### 问题 7: 配置文件路径问题

```bash
# 查看配置文件应该在哪里
python -c "
import sys
from pathlib import Path
if sys.platform == 'win32':
    import os
    config_dir = Path(os.getenv('APPDATA', Path.home() / 'AppData' / 'Roaming'))
elif sys.platform == 'darwin':
    config_dir = Path.home() / 'Library' / 'Application Support'
else:
    import os
    config_dir = Path(os.getenv('XDG_CONFIG_HOME', Path.home() / '.config'))
print(f'Config dir: {config_dir / \"my-cli\"}')
"

# 创建配置目录（如果不存在）
mkdir -p ~/.config/my-cli  # Linux/macOS
mkdir -p "$APPDATA\my-cli"  # Windows
```

## 📚 实际案例

### 案例 1: GitHub API

```yaml
# github-api.yaml
openapi: 3.0.0
info:
  title: GitHub API
  version: 1.0.0
servers:
  - url: https://api.github.com
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
security:
  - bearerAuth: []
paths:
  /user:
    get:
      operationId: getUser
      summary: Get authenticated user
      responses:
        '200':
          description: Success
```

```bash
# 生成 CLI
cli4agent from-openapi --openapi github-api.yaml --output github-cli
cd github-cli && pip install -e .

# 使用
github-cli --auth-token "ghp_xxx" --output pretty get-user
```

### 案例 2: Cookie 认证的内部 API

```yaml
# internal-api.yaml
openapi: 3.0.0
info:
  title: Internal API
  version: 1.0.0
servers:
  - url: https://internal.company.com
components:
  securitySchemes:
    cookieAuth:
      type: apiKey
      in: cookie
      name: sessionId
security:
  - cookieAuth: []
paths:
  /api/data:
    get:
      operationId: getData
      summary: Get data
      responses:
        '200':
          description: Success
```

```bash
# 生成和使用
cli4agent from-openapi --openapi internal-api.yaml --output internal-cli
cd internal-cli && pip install -e .

# 配置认证
cat > ~/.config/internal-cli/config.json << 'EOF'
{
  "base_url": "https://internal.company.com",
  "auth_type": "cookie",
  "auth_token": "your-session-id",
  "timeout": 30
}
EOF

# 使用
internal-cli --output pretty get-data

# 验证 HTTP 请求
# 生成的 CLI 会自动发送：
# Cookie: sessionId=your-session-id
```

### 案例 3: MCP 服务器与 Cookie 认证 ✨

```bash
# 1. 启动测试 MCP 服务器
python run_mcp_server_test.py
# 输出：
# ============================================================
# MCP Server with Cookie Authentication
# ============================================================
# Server URL: http://localhost:8767
# Valid Session ID: demo-session-abc123
#
# Available Tools:
#   - test_add: Add two numbers
#   - test_echo: Echo input text
#   - test_greet: Greet by name
# ============================================================

# 2. 生成 CLI（带认证）
cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token demo-session-abc123 \
  --output mcp-tools-cli

# 输出：
# Connecting to MCP server: http://localhost:8767
# Found 3 tools
# Generating CLI to: mcp-tools-cli
# [OK] Generated CLI: mcp-tools-cli

# 3. 安装和使用
cd mcp-tools-cli
pip install -e .

# 配置文件（Windows）
mkdir -p "C:\Users\<User>\AppData\Roaming\mcp_tools_cli"
echo '{"base_url": "http://localhost:8767", "auth_type": "cookie", "auth_token": "demo-session-abc123"}' > \
  "C:\Users\<User>\AppData\Roaming\mcp_tools_cli\config.json"

# 测试工具
mcp-tools-cli --output pretty test-add --a 100 --b 200
# 输出：
# {
#   "content": [{"type": "text", "text": "100 + 200 = 300"}],
#   "isError": false
# }

mcp-tools-cli --output pretty test-echo --text "Hello from MCP!"
# 输出：
# {
#   "content": [{"type": "text", "text": "Echo: Hello from MCP!"}],
#   "isError": false
# }

# 4. 验证认证失败（使用错误的 session）
echo '{"auth_token": "wrong-session"}' > config.json
mcp-tools-cli test-add --a 1 --b 1
# 输出：
# Error: HTTP error: 401 Unauthorized
```

## 🧪 测试

```bash
# 运行测试套件
pytest tests/ -v

# 运行特定测试
pytest tests/openapi/ -v
pytest tests/mcp/ -v

# 生成覆盖率报告
pytest --cov=cli4agent --cov-report=html
```

## 🤝 贡献

欢迎贡献！请随时提交 Pull Request。

## 📄 许可证

MIT License - 详见 LICENSE 文件。

## 🔗 相关资源

- [Model Context Protocol (MCP)](https://modelcontextprotocol.io/)
- [OpenAPI 规范](https://swagger.io/specification/)
- [Cookie 认证文档](COOKIE_AUTH.md)
- [MCP Cookie 认证验证报告](MCP_COOKIE_AUTH_E2E_VERIFICATION.md) ✨
- [MCP Cookie 认证教程](MCP_COOKIE_AUTH_TUTORIAL.md)
- [完整测试步骤](TEST_MANUAL_STEPS.md)
