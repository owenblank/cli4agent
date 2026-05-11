# cli4agent 详细使用指南

本指南提供 cli4agent 的完整使用流程和最佳实践。

## 目录

- [OpenAPI 方式完整流程](#openapi-方式完整流程)
- [MCP 方式完整流程](#mcp-方式完整流程)
- [认证方式详解](#认证方式详解)
- [常见使用场景](#常见使用场景)
- [故障排除](#故障排除)
- [最佳实践](#最佳实践)

---

## OpenAPI 方式完整流程

### 步骤 1: 准备 OpenAPI 规范

#### 从零创建规范

```yaml
# my-api.yaml
openapi: 3.0.3
info:
  title: 用户管理 API
  version: 1.0.0
  description: 用户管理系统的 API 接口
  contact:
    name: API 支持
    email: support@example.com

servers:
  - url: https://api.example.com/v1
    description: 生产环境
  - url: https://staging-api.example.com/v1
    description: 测试环境

# 认证定义
components:
  securitySchemes:
    # Bearer Token（最常见）
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
      description: JWT Bearer token 认证

    # API Key
    apiKeyAuth:
      type: apiKey
      in: header
      name: X-API-Key
      description: API Key 认证

    # Cookie 认证 ✨
    cookieAuth:
      type: apiKey
      in: cookie
      name: sessionId
      description: Session ID Cookie 认证

    # Basic Auth
    basicAuth:
      type: http
      scheme: basic
      description: 基本认证

# 全局安全要求
security:
  - bearerAuth: []
  # 或使用其他认证
  # - cookieAuth: []
  # - apiKeyAuth: []

# API 路径
paths:
  # 用户列表
  /users:
    get:
      operationId: listUsers
      summary: 获取用户列表
      description: 获取系统中所有用户的列表
      tags:
        - Users
      parameters:
        - name: page
          in: query
          description: 页码（从 1 开始）
          schema:
            type: integer
            default: 1
            minimum: 1
        - name: limit
          in: query
          description: 每页数量
          schema:
            type: integer
            default: 20
            minimum: 1
            maximum: 100
        - name: status
          in: query
          description: 用户状态筛选
          schema:
            type: string
            enum: [active, inactive, suspended]
      responses:
        '200':
          description: 成功
          content:
            application/json:
              schema:
                type: object
                properties:
                  data:
                    type: array
                    items:
                      $ref: '#/components/schemas/User'
                  pagination:
                    type: object
                    properties:
                      page:
                        type: integer
                      limit:
                        type: integer
                      total:
                        type: integer

    post:
      operationId: createUser
      summary: 创建用户
      description: 创建新用户
      tags:
        - Users
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CreateUserRequest'
      responses:
        '201':
          description: 创建成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/User'
        '400':
          description: 请求参数错误

  # 单个用户
  /users/{userId}:
    get:
      operationId: getUserById
      summary: 获取用户详情
      tags:
        - Users
      parameters:
        - name: userId
          in: path
          required: true
          description: 用户 ID
          schema:
            type: integer
      responses:
        '200':
          description: 成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/User'
        '404':
          description: 用户不存在

    put:
      operationId: updateUser
      summary: 更新用户
      tags:
        - Users
      parameters:
        - name: userId
          in: path
          required: true
          schema:
            type: integer
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/UpdateUserRequest'
      responses:
        '200':
          description: 更新成功
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/User'

    delete:
      operationId: deleteUser
      summary: 删除用户
      tags:
        - Users
      parameters:
        - name: userId
          in: path
          required: true
          schema:
            type: integer
      responses:
        '204':
          description: 删除成功

# 数据模型定义
components:
  schemas:
    User:
      type: object
      properties:
        id:
          type: integer
          description: 用户 ID
          example: 123
        name:
          type: string
          description: 用户名
          example: "张三"
        email:
          type: string
          format: email
          description: 邮箱
          example: "zhangsan@example.com"
        status:
          type: string
          enum: [active, inactive, suspended]
          description: 用户状态
        createdAt:
          type: string
          format: date-time
          description: 创建时间

    CreateUserRequest:
      type: object
      required:
        - name
        - email
      properties:
        name:
          type: string
          minLength: 1
          maxLength: 100
          example: "李四"
        email:
          type: string
          format: email
          example: "lisi@example.com"
        password:
          type: string
          format: password
          minLength: 8
          description: 密码（最少 8 位）

    UpdateUserRequest:
      type: object
      properties:
        name:
          type: string
          minLength: 1
          maxLength: 100
        email:
          type: string
          format: email
        status:
          type: string
          enum: [active, inactive, suspended]
```

#### 从现有 API 获取规范

```bash
# 许多 API 提供公开的 OpenAPI 规范
# 例如：
# - Swagger UI: https://api.example.com/swagger.yaml
# - 直接下载: curl https://api.example.com/openapi.json

# 下载规范
curl -o api-spec.yaml https://api.example.com/openapi.yaml

# 或使用 wget
wget https://api.example.com/openapi.yaml -O api-spec.json
```

### 步骤 2: 生成 CLI

```bash
# 基本命令
cli4agent from-openapi \
  --openapi my-api.yaml \
  --output my-api-cli

# 完整参数示例
cli4agent from-openapi \
  --openapi my-api.yaml \
  --output my-api-cli \
  --project-name my-custom-cli \
  --pack
```

**参数说明：**
- `--openapi`: OpenAPI 规范文件路径（必需）
- `--output`: 输出目录（必需）
- `--project-name`: 自定义项目名称（可选）
- `--pack`: 同时生成 .pyz 可执行文件（可选）

### 步骤 3: 检查生成的代码

```bash
# 查看生成的目录结构
cd my-api-cli
find . -type f -name "*.py"

# 典型输出：
# ./src/my_api_cli/__main__.py
# ./src/my_api_cli/cli.py
# ./src/my_api_cli/http_client.py
# ./src/my_api_cli/config.py
# ./src/my_api_cli/utils.py
# ./pyproject.toml
# ./README.md
```

### 步骤 4: 安装 CLI

```bash
# 方法 1: 可编辑安装（推荐用于开发）
pip install -e .

# 方法 2: 使用 uv（更快）
uv pip install -e .

# 方法 3: 从 wheel 文件安装
uv build
pip install dist/my_api_cli-1.0.0-py3-none-any.whl
```

### 步骤 5: 配置认证

#### 方法 A: 命令行参数（测试推荐）

```bash
# Bearer Token
my-api-cli --auth-token "your-jwt-token" list-users

# API Key
my-api-cli --api-key "your-api-key" list-users

# Cookie 认证 ✨
my-api-cli --session-id "your-session-id" list-users
```

#### 方法 B: 配置文件（生产推荐）

```bash
# 1. 找到配置文件位置
# Windows: %APPDATA%\my-api-cli\config.json
# macOS: ~/Library/Application Support/my-api-cli/config.json
# Linux: ~/.config/my-api-cli/config.json

# 2. 创建配置目录
mkdir -p ~/.config/my-api-cli

# 3. 创建配置文件
cat > ~/.config/my-api-cli/config.json << 'EOF'
{
  "base_url": "https://api.example.com/v1",
  "auth_type": "bearer",
  "auth_token": "your-production-token",
  "timeout": 30
}
EOF

# 4. 设置文件权限（仅拥有者可读写）
chmod 600 ~/.config/my-api-cli/config.json

# 5. 使用（无需传递认证参数）
my-api-cli list-users
```

### 步骤 6: 使用 CLI 命令

#### 查看帮助

```bash
# 全局帮助
my-api-cli --help

# 特定命令帮助
my-api-cli list-users --help
my-api-cli create-user --help
my-api-cli get-user-by-id --help
```

#### GET 请求示例

```bash
# 1. 简单列表
my-api-cli --output pretty list-users

# 2. 带查询参数
my-api-cli --output pretty list-users \
  --page 1 \
  --limit 10 \
  --status "active"

# 3. Path 参数
my-api-cli --output pretty get-user-by-id --userId 123
```

#### POST 请求示例

```bash
# 1. 使用展开参数（推荐）
my-api-cli --output pretty create-user \
  --name "张三" \
  --email "zhangsan@example.com" \
  --password "securepass123"

# 2. 使用 JSON 文件（Windows 推荐）
# 创建请求文件
cat > create_user.json << 'EOF'
{
  "name": "李四",
  "email": "lisi@example.com",
  "password": "securepass456"
}
EOF

# 使用文件
my-api-cli --output pretty create-user --raw-data create_user.json

# 3. 使用 JSON 字符串
my-api-cli --output pretty create-user \
  --raw-data '{"name": "王五", "email": "wangwu@example.com"}'
```

#### PUT/PATCH 请求示例

```bash
# 1. 展开参数
my-api-cli --output pretty update-user \
  --userId 123 \
  --name "新名字" \
  --status "active"

# 2. 使用 raw-data
my-api-cli --output pretty update-user \
  --userId 123 \
  --raw-data '{"name": "更新名字", "email": "newemail@example.com"}'
```

#### DELETE 请求示例

```bash
my-api-cli delete-user --userId 123
```

### 步骤 7: 输出处理

```bash
# 1. JSON 输出（默认）
my-api-cli list-users

# 2. 美化输出
my-api-cli --output pretty list-users

# 3. 保存到文件
my-api-cli --output json list-users > users.json

# 4. 管道处理
my-api-cli --output json list-users | jq '.data[] | .name'

# 5. 与其他工具集成
my-api-cli --output json list-users | grep '"name"' | wc -l
```

---

## MCP 方式完整流程

### 步骤 1: 准备 MCP 服务器

#### 检查服务器可用性

```bash
# 测试 MCP 服务器连接
curl -X POST http://your-mcp-server.com \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
      "protocolVersion": "2024-11-05",
      "capabilities": {},
      "clientInfo": {
        "name": "test-client",
        "version": "1.0.0"
      }
    }
  }'
```

#### 服务器认证配置

如果 MCP 服务器使用 Cookie 认证：

```python
# 服务器端代码示例（Python）
from http.server import BaseHTTPRequestHandler

class MyMCPHandler(BaseHTTPRequestHandler):
    def _check_auth(self):
        """检查 Cookie 认证"""
        cookie = self.headers.get('Cookie', '')
        if not cookie:
            return False

        # 解析 sessionId
        for part in cookie.split(';'):
            part = part.strip()
            if part.startswith('sessionId='):
                session_id = part.split('=', 1)[1]
                # 验证 session_id
                return self.validate_session(session_id)

        return False

    def do_POST(self):
        # 检查认证（initialize 除外）
        if self.path != '/initialize':
            if not self._check_auth():
                self.send_error(401, "Unauthorized")
                return

        # 处理 MCP 请求
        ...
```

### 步骤 2: 生成 CLI

```bash
# 基本命令
cli4agent from-mcp \
  --mcp-url http://your-mcp-server.com \
  --output my-mcp-cli

# SSE 服务器
cli4agent from-mcp \
  --mcp-url https://gitmcp.io/username/repo \
  --output my-mcp-cli

# 带打包
cli4agent from-mcp \
  --mcp-url http://your-mcp-server.com \
  --output my-mcp-cli \
  --pack
```

### 步骤 3: 配置认证

```bash
# 创建配置文件
mkdir -p ~/.config/my-mcp-cli
cat > ~/.config/my-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://your-mcp-server.com",
  "auth_type": "cookie",
  "auth_token": "your-session-id-here",
  "timeout": 30
}
EOF

chmod 600 ~/.config/my-mcp-cli/config.json
```

### 步骤 4: 使用 CLI

```bash
# 安装
cd my-mcp-cli
pip install -e .

# 查看可用工具
my-mcp-cli --help

# 调用工具
my-mcp-cli --session-id "your-session" tool-name \
  --arg1 value1 \
  --arg2 value2

# 使用配置文件
my-mcp-cli tool-name --arg value
```

### MCP 工具调用示例

```bash
# 工具 1: 天气查询
my-mcp-cli get-weather --location "北京"

# 工具 2: 数据库查询
my-mcp-cli query-database \
  --table "users" \
  --filter '{"status": "active"}'

# 工具 3: 文件操作
my-mcp-cli read-file --path "/path/to/file.txt"
```

---

## 认证方式详解

### 1. Bearer Token 认证

**适用场景：** OAuth2、JWT、现代 Web API

```yaml
# OpenAPI 定义
components:
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
security:
  - bearerAuth: []
```

```bash
# 使用方法
my-api-cli --auth-token "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." list-users

# 配置文件
{
  "auth_type": "bearer",
  "auth_token": "your-jwt-token"
}
```

**HTTP Header:**
```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### 2. API Key 认证

**适用场景：** API 密钥、简单 Token

```yaml
# OpenAPI 定义
components:
  securitySchemes:
    apiKeyAuth:
      type: apiKey
      in: header      # 或 query
      name: X-API-Key
security:
  - apiKeyAuth: []
```

```bash
# 使用方法
my-api-cli --api-key "sk_live_1234567890" list-users

# 配置文件
{
  "auth_type": "apikey",
  "auth_token": "sk_live_1234567890"
}
```

**HTTP Header:**
```http
X-API-Key: sk_live_1234567890
```

### 3. Cookie 认证 ✨

**适用场景：** Web 应用、Session 管理

```yaml
# OpenAPI 定义
components:
  securitySchemes:
    cookieAuth:
      type: apiKey
      in: cookie
      name: sessionId
security:
  - cookieAuth: []
```

```bash
# 使用方法
my-api-cli --session-id "abc123def456" list-users

# 配置文件
{
  "auth_type": "cookie",
  "auth_token": "abc123def456"
}
```

**HTTP Header:**
```http
Cookie: sessionId=abc123def456
```

### 4. Basic Auth 认证

**适用场景：** 内部 API、简单认证

```yaml
# OpenAPI 定义
components:
  securitySchemes:
    basicAuth:
      type: http
      scheme: basic
security:
  - basicAuth: []
```

```bash
# 生成 base64 token
TOKEN=$(echo -n 'username:password' | base64)
echo $TOKEN  # dXNlcm5hbWU6cGFzc3dvcmQ=

# 使用方法
my-api-cli --auth-token "dXNlcm5hbWU6cGFzc3dvcmQ=" list-users

# 配置文件
{
  "auth_type": "basic",
  "auth_token": "dXNlcm5hbWU6cGFzc3dvcmQ="
}
```

**HTTP Header:**
```http
Authorization: Basic dXNlcm5hbWU6cGFzc3dvcmQ=
```

---

## 常见使用场景

### 场景 1: CI/CD 自动化

```bash
#!/bin/bash
# deploy.sh

# 配置
CLI_NAME="my-api-cli"
API_TOKEN="${DEPLOY_API_TOKEN}"

# 函数：调用 API
call_api() {
  $CLI_NAME --auth-token "$API_TOKEN" "$@"
}

# 检查服务状态
call_api check-health

# 获取部署配置
call_api get-deployment-config --env production

# 触发部署
call_api trigger-deployment \
  --service "web-app" \
  --version "$VERSION" \
  --raw-data deploy-config.json
```

### 场景 2: 数据导入导出

```bash
# 导出数据
my-api-cli --output json list-users \
  --limit 1000 > users.json

# 处理数据
jq '.data[] | select(.status == "active")' users.json > active_users.json

# 导入数据
cat new_users.json | while read user; do
  my-api-cli create-user --raw-data "$user"
done
```

### 场景 3: 监控和告警

```bash
#!/bin/bash
# monitor.sh

while true; do
  # 检查 API 状态
  STATUS=$(my-api-cli --output json health-check | jq '.status')

  if [ "$STATUS" != "ok" ]; then
    echo "警告: API 状态异常" | mail -s "API 告警" admin@example.com
  fi

  # 检查错误率
  ERROR_RATE=$(my-api-cli --output json get-metrics \
    | jq '.error_rate')

  if (( $(echo "$ERROR_RATE > 0.05" | bc -l) )); then
    echo "错误率过高: $ERROR_RATE" | mail -s "错误率告警" admin@example.com
  fi

  sleep 300  # 每 5 分钟检查一次
done
```

---

## 故障排除

### 问题 1: 命令找不到

```bash
# 症状
my-api-cli: command not found

# 解决方案
# 1. 确认已安装
pip list | grep my-api-cli

# 2. 重新安装
cd my-api-cli
pip install -e .

# 3. 使用完整路径
python -m my_api_cli --help

# 4. 检查 PATH
echo $PATH | grep "$HOME/.local/bin"
```

### 问题 2: 认证失败

```bash
# 症状
HTTP 401: Unauthorized

# 解决方案
# 1. 检查配置
cat ~/.config/my-api-cli/config.json | jq '.'

# 2. 测试 token
curl -H "Authorization: Bearer your-token" \
  https://api.example.com/users

# 3. 尝试不同的认证方式
my-api-cli --auth-token "Bearer your-token" list-users

# 4. 查看详细错误
CLI4AGENT_SSL_VERIFY=false my-api-cli --auth-token "token" list-users
```

### 问题 3: 参数解析错误

```bash
# 症状
error: unrecognized arguments: --some-param

# 解决方案
# 1. 检查参数顺序（全局参数在前）
# ❌ 错误
my-api-cli list-users --auth-token "token"

# ✅ 正确
my-api-cli --auth-token "token" list-users

# 2. 查看帮助
my-api-cli list-users --help

# 3. 检查参数拼写
my-api-cli --help | grep -i limit
```

---

## 最佳实践

### 1. 安全实践

```bash
# ❌ 不好：token 在命令行历史
my-api-cli --auth-token "secret-token" list-users

# ✅ 好：使用配置文件
cat > ~/.config/my-api-cli/config.json << 'EOF'
{
  "auth_type": "bearer",
  "auth_token": "secret-token"
}
EOF
chmod 600 ~/.config/my-api-cli/config.json
my-api-cli list-users

# ✅ 更好：使用环境变量
export MY_API_TOKEN="secret-token"
my-api-cli --auth-token "$MY_API_TOKEN" list-users
```

### 2. 错误处理

```bash
#!/bin/bash
# script.sh

set -e  # 遇到错误立即退出

# 捕获错误并处理
if ! my-api-cli --output json list-users > users.json 2>&1; then
  echo "错误: 无法获取用户列表"
  exit 1
fi

# 检查输出
if [ ! -s users.json ]; then
  echo "错误: 输出文件为空"
  exit 1
fi
```

### 3. 日志记录

```bash
#!/bin/bash
# 带日志的脚本

LOG_FILE="api_calls_$(date +%Y%m%d).log"

log() {
  echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE"
}

log "开始数据同步"

my-api-cli --output json sync-data \
  --raw-data sync-request.json 2>&1 | tee -a "$LOG_FILE"

log "数据同步完成"
```

### 4. 批量操作

```bash
# 并行处理
for id in $(seq 1 100); do
  my-api-cli --output json get-user-by-id --userId "$id" | \
    jq '.data.email' &
done

wait  # 等待所有后台任务完成
```

---

## 快速参考

### 命令模板

```bash
# 基本格式
cli-name [全局选项] <命令> [命令参数]

# 全局选项
--auth-token TOKEN    # Bearer/Basic 认证
--api-key KEY         # API Key 认证
--session-id ID       # Cookie 认证 ✨
--output FORMAT       # 输出格式 (json/pretty)

# 常用命令
list-users            # 列表查询
get-user-by-id        # 详情查询
create-user           # 创建资源
update-user           # 更新资源
delete-user           # 删除资源

# 命令参数
--param value          # 命名参数
--raw-data FILE       # JSON 文件
--raw-data '{"a":1}'  # JSON 字符串
```

### 配置文件模板

```json
{
  "base_url": "https://api.example.com",
  "auth_type": "bearer",
  "auth_token": "your-token-here",
  "timeout": 30
}
```

### 常见错误代码

| HTTP 状态 | 含义 | 常见原因 |
|----------|------|---------|
| 200 | 成功 | - |
| 201 | 创建成功 | - |
| 400 | 请求错误 | 参数格式错误 |
| 401 | 未授权 | Token 无效/过期 |
| 403 | 禁止访问 | 权限不足 |
| 404 | 未找到 | 资源不存在 |
| 500 | 服务器错误 | API 内部错误 |

---

**更多资源：**

- [OpenAPI 规范](https://swagger.io/specification/)
- [MCP 协议](https://modelcontextprotocol.io/)
- [项目 README](README.md)
- [Cookie 认证](COOKIE_AUTH.md)
