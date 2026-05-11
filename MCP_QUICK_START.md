# MCP Cookie 认证完整指南

本指南提供了使用 cli4agent 从带 Cookie 认证的 MCP 服务器生成 CLI 工具的完整流程。

## 目录

1. [概述](#概述)
2. [前提条件](#前提条件)
3. [快速开始](#快速开始)
4. [详细步骤](#详细步骤)
5. [配置管理](#配置管理)
6. [故障排除](#故障排除)
7. [实际应用场景](#实际应用场景)

---

## 概述

MCP (Model Context Protocol) 服务器可以使用 Cookie 认证来保护工具调用。cli4agent 完全支持从带 Cookie 认证的 MCP 服务器生成 CLI 工具。

### 支持的认证方式

| 认证类型 | 说明 | 参数 | HTTP Header |
|---------|------|------|-------------|
| **Cookie** | Session ID 认证 | `--auth-type cookie --auth-token session-id` | `Cookie: sessionId=xxx` |
| **Bearer** | Token 认证 | `--auth-type bearer --auth-token token` | `Authorization: Bearer xxx` |
| **Basic** | 基本认证 | `--auth-type basic --auth-token credentials` | `Authorization: Basic xxx` |
| **None** | 无认证 | `--auth-type none` | 无 |

---

## 前提条件

### 系统要求

- Python 3.8+
- pip 或 uv
- 网络连接（用于访问 MCP 服务器）

### 安装 cli4agent

```bash
# 从源码安装
git clone https://github.com/yourusername/cli4agent.git
cd cli4agent
pip install -e .

# 或使用 uv（推荐）
uv pip install -e .
```

---

## 快速开始

### 5 分钟快速体验

```bash
# 1. 启动测试 MCP 服务器（已包含在项目中）
python run_mcp_server_test.py

# 2. 生成 CLI（在另一个终端）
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
echo '{"base_url": "http://localhost:8767", "auth_type": "cookie", "auth_token": "demo-session-abc123"}' > \
  "C:\Users\<User>\AppData\Roaming\test_mcp_cli\config.json"

# 5. 使用 CLI
test-mcp-cli --output pretty test-add --a 100 --b 200
test-mcp-cli --output pretty test-echo --text "Hello MCP!"
test-mcp-cli --output pretty test-greet --name "World"
```

---

## 详细步骤

### 步骤 1: 了解你的 MCP 服务器

在开始之前，需要了解以下信息：

1. **MCP 服务器 URL**
2. **认证方式**（Cookie、Bearer、Basic 或 None）
3. **认证凭证**（Session ID、Token 等）
4. **可用工具列表**

#### 检查 MCP 服务器状态

```bash
# 测试服务器连接（无需认证的 initialize 请求）
curl -X POST http://your-mcp-server.com \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'

# 预期响应：
# {
#   "jsonrpc": "2.0",
#   "id": 1,
#   "result": {
#     "protocolVersion": "2024-11-05",
#     "serverInfo": {...},
#     "capabilities": {...}
#   }
# }
```

#### 检查认证要求

```bash
# 尝试获取工具列表（可能需要认证）
curl -X POST http://your-mcp-server.com \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}'

# 如果返回 401 Unauthorized，说明需要认证
# 使用 Cookie 认证重试
curl -X POST http://your-mcp-server.com \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=your-session-id" \
  -d '{"jsonrpc": "2.0", "id": 3, "method": "tools/list"}'
```

### 步骤 2: 生成 CLI 工具

#### 基本生成命令

```bash
cli4agent from-mcp \
  --mcp-url http://your-mcp-server.com \
  --output my-mcp-cli
```

#### 带 Cookie 认证的生成命令

```bash
cli4agent from-mcp \
  --mcp-url http://your-mcp-server.com \
  --auth-type cookie \
  --auth-token your-session-id \
  --output my-mcp-cli
```

#### 生成命令参数说明

| 参数 | 必需 | 说明 | 示例 |
|------|------|------|------|
| `--mcp-url` | ✅ | MCP 服务器 URL | `http://localhost:8767` |
| `--output` | ✅ | 输出目录 | `my-mcp-cli` |
| `--auth-type` | ❌ | 认证类型 | `cookie`, `bearer`, `basic`, `none` |
| `--auth-token` | ❌ | 认证凭证 | `demo-session-abc123` |
| `--timeout` | ❌ | 连接超时（秒） | `30` |
| `--pack` | ❌ | 同时打包为 .pyz | - |

#### 生成输出示例

```bash
$ cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token demo-session-abc123 \
  --output test-mcp-cli

Connecting to MCP server: http://localhost:8767
Found 3 tools
Generating CLI to: test-mcp-cli
[OK] Generated CLI: test-mcp-cli
  Location: test-mcp-cli

To run the generated CLI:
  cd test-mcp-cli
  uv run python -m test_mcp_cli --help
```

### 步骤 3: 安装生成的 CLI

#### 方法 1: 使用 pip 安装（推荐）

```bash
cd my-mcp-cli
pip install -e .
```

#### 方法 2: 使用 uv 安装（更快）

```bash
cd my-mcp-cli
uv pip install -e .
```

#### 方法 3: 直接运行（无需安装）

```bash
cd my-mcp-cli
python -m my_mcp_cli --help
```

### 步骤 4: 配置认证

#### 配置文件位置

配置文件位置根据操作系统自动确定：

| 操作系统 | 配置文件路径 |
|---------|-------------|
| **Linux** | `~/.config/my-mcp-cli/config.json` |
| **macOS** | `~/Library/Application Support/my-mcp-cli/config.json` |
| **Windows** | `%APPDATA%\my-mcp-cli\config.json` |

#### 创建配置文件

**Linux/macOS:**

```bash
mkdir -p ~/.config/my-mcp-cli
cat > ~/.config/my-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://your-mcp-server.com",
  "auth_type": "cookie",
  "auth_token": "your-session-id-here",
  "timeout": 30
}
EOF
```

**Windows (PowerShell):**

```powershell
$config = @{
    base_url = "http://your-mcp-server.com"
    auth_type = "cookie"
    auth_token = "your-session-id-here"
    timeout = 30
} | ConvertTo-Json

$configDir = "$env:APPDATA\my-mcp-cli"
New-Item -ItemType Directory -Force -Path $configDir
$config | Out-File -FilePath "$configDir\config.json" -Encoding UTF8
```

**Windows (CMD):**

```cmd
mkdir %APPDATA%\my-mcp-cli
echo {"base_url": "http://your-mcp-server.com", "auth_type": "cookie", "auth_token": "your-session-id-here", "timeout": 30} > %APPDATA%\my-mcp-cli\config.json
```

#### 配置文件格式

```json
{
  "base_url": "http://localhost:8767",     // MCP 服务器 URL
  "auth_type": "cookie",                    // 认证类型
  "auth_token": "demo-session-abc123",     // Session ID
  "timeout": 30                             // 请求超时（秒）
}
```

### 步骤 5: 使用 CLI 工具

#### 查看帮助

```bash
# 查看主帮助
my-mcp-cli --help

# 查看具体命令帮助
my-mcp-cli tool-name --help
```

#### 基本使用

```bash
# 使用配置文件中的认证
my-mcp-cli tool-name --arg1 value1 --arg2 value2

# 指定输出格式
my-mcp-cli --output pretty tool-name --arg value
my-mcp-cli --output json tool-name --arg value
```

#### 临时覆盖认证参数

```bash
# 使用不同的 Session ID
my-mcp-cli --session-id "different-session" tool-name --arg value

# 使用不同的认证类型
my-mcp-cli --auth-type bearer --auth-token "token" tool-name --arg value
```

---

## 配置管理

### 环境变量支持

cli4agent 支持通过环境变量设置认证凭证：

```bash
# Bearer Token 认证
export MCP_BEARER_TOKEN="your-bearer-token"
cli4agent from-mcp --mcp-url http://server.com --auth-type bearer --output my-cli

# API Key 认证
export MCP_API_KEY="your-api-key"
cli4agent from-mcp --mcp-url http://server.com --auth-type apikey --output my-cli
```

### 配置文件优先级

1. **命令行参数**（最高优先级）
2. **环境变量**
3. **配置文件**
4. **默认值**（最低优先级）

```bash
# 命令行参数会覆盖配置文件
my-mcp-cli --session-id "override-session" tool-name --arg value
```

### 多配置管理

如果有多个 MCP 服务器，可以为每个创建独立的 CLI：

```bash
# 生成不同的 CLI
cli4agent from-mcp --mcp-url http://server1.com --output cli1
cli4agent from-mcp --mcp-url http://server2.com --output cli2

# 每个 CLI 有独立的配置文件
~/.config/cli1/config.json
~/.config/cli2/config.json
```

---

## 故障排除

### 问题 1: 生成失败 - Unauthorized

**错误信息:**
```
Error: Unauthorized
Connecting to MCP server: http://localhost:8767
```

**解决方案:**

1. 检查 MCP 服务器是否需要认证
2. 确认认证类型和凭证是否正确
3. 使用正确的认证参数重新生成

```bash
# 检查认证
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=your-session-id" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}'

# 使用正确的认证重新生成
cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token your-session-id \
  --output my-mcp-cli
```

### 问题 2: CLI 调用失败 - 401 Unauthorized

**错误信息:**
```
Error: HTTP error: 401 Unauthorized
```

**解决方案:**

1. 检查配置文件是否存在
2. 验证配置文件中的 Session ID 是否正确
3. 确认 MCP 服务器是否仍然接受该 Session ID

```bash
# 检查配置文件
cat ~/.config/my-mcp-cli/config.json
# Windows: type %APPDATA%\my-mcp-cli\config.json

# 测试 Session ID 是否有效
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=your-session-id" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "tool_name", "arguments": {}}}'
```

### 问题 3: 配置文件未生效

**可能原因:**
- 配置文件路径不正确
- 配置文件格式错误
- 配置文件编码问题

**解决方案:**

```bash
# 1. 确认配置文件路径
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
print(f'Config path: {config_dir / \"my-mcp-cli\" / \"config.json\"}')
"

# 2. 验证配置文件格式
python -c "import json; print(json.dumps(json.load(open('~/.config/my-mcp-cli/config.json')), indent=2))"

# 3. 重新创建配置文件
rm ~/.config/my-mcp-cli/config.json
# 重新创建（参考上面的命令）
```

### 问题 4: 工具调用超时

**错误信息:**
```
Error: Connection error: timeout
```

**解决方案:**

```bash
# 1. 增加超时时间
# 编辑配置文件
{
  "timeout": 60  // 增加到 60 秒
}

# 2. 检查网络连接
ping your-mcp-server.com

# 3. 检查服务器状态
curl -X POST http://your-mcp-server.com \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'
```

---

## 实际应用场景

### 场景 1: 企业内部 MCP 服务器

**场景描述:**
企业内部部署了 MCP 服务器，使用 Cookie 认证控制访问。

**解决方案:**

```bash
# 1. 从 IT 部门获取 Session ID
SESSION_ID="corp-session-xyz789"

# 2. 生成 CLI
cli4agent from-mcp \
  --mcp-url https://internal-mcp.company.com \
  --auth-type cookie \
  --auth-token $SESSION_ID \
  --output corp-tools-cli

# 3. 安装和配置
cd corp-tools-cli
pip install -e .

mkdir -p ~/.config/corp-tools-cli
cat > ~/.config/corp-tools-cli/config.json << EOF
{
  "base_url": "https://internal-mcp.company.com",
  "auth_type": "cookie",
  "auth_token": "$SESSION_ID",
  "timeout": 30
}
EOF

# 4. 使用企业工具
corp-tools-cli query-data --query "SELECT * FROM users"
corp-tools-cli generate-report --format pdf --month "2026-04"
```

### 场景 2: 开发测试环境

**场景描述:**
开发环境需要快速测试 MCP 服务器和 CLI 集成。

**解决方案:**

```bash
# 1. 启动测试服务器
python run_mcp_server_test.py

# 2. 生成 CLI
cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token demo-session-abc123 \
  --output dev-cli

# 3. 测试工具
cd dev-cli && pip install -e .
dev-cli test-add --a 100 --b 200
dev-cli test-echo --text "Test message"
dev-cli test-greet --name "Developer"

# 4. 集成到 CI/CD
# 在 CI/CD 脚本中使用 CLI 进行自动化测试
```

### 场景 3: 多环境部署

**场景描述:**
需要为开发、测试、生产环境分别配置 MCP CLI。

**解决方案:**

```bash
# 1. 为每个环境生成独立的 CLI
cli4agent from-mcp --mcp-url https://dev-mcp.com --auth-type cookie --auth-token $DEV_SESSION --output dev-cli
cli4agent from-mcp --mcp-url https://test-mcp.com --auth-type cookie --auth-token $TEST_SESSION --output test-cli
cli4agent from-mcp --mcp-url https://prod-mcp.com --auth-type cookie --auth-token $PROD_SESSION --output prod-cli

# 2. 分别安装和配置
for env in dev test prod; do
  cd ${env}-cli
  pip install -e .
  mkdir -p ~/.config/${env}-cli
  # 配置对应的 Session ID
  cd ..
done

# 3. 使用环境特定的 CLI
dev-cli tool-name --arg value    # 开发环境
test-cli tool-name --arg value   # 测试环境
prod-cli tool-name --arg value   # 生产环境
```

---

## 最佳实践

### 1. 安全性

- **永远不要**在代码中硬编码 Session ID
- **始终使用**配置文件或环境变量存储敏感信息
- **定期轮换** Session ID
- **限制**配置文件权限（`chmod 600 config.json`）

### 2. 配置管理

- **使用版本控制**管理配置文件模板（不包含真实凭证）
- **使用环境变量**管理不同环境的配置
- **文档化**配置项和可选值

### 3. 错误处理

- **总是检查** CLI 退出码
- **实现重试机制**处理网络错误
- **记录详细日志**用于故障排除

### 4. 性能优化

- **使用 uv** 加速安装
- **打包为 .pyz** 简化分发
- **缓存**常用工具的输出

---

## 总结

通过本指南，你已经学会了：

1. ✅ 从带 Cookie 认证的 MCP 服务器生成 CLI
2. ✅ 配置和管理认证凭证
3. ✅ 使用生成的 CLI 工具
4. ✅ 排除常见问题
5. ✅ 应用到实际场景

**下一步:**
- 查看 [MCP_COOKIE_AUTH_E2E_VERIFICATION.md](MCP_COOKIE_AUTH_E2E_VERIFICATION.md) 了解完整的验证报告
- 参考 [README.md](README.md) 了解更多高级功能
- 阅读 [TEST_MANUAL_STEPS.md](TEST_MANUAL_STEPS.md) 学习手动测试步骤

**获取帮助:**
- GitHub Issues: https://github.com/yourusername/cli4agent/issues
- MCP 官方文档: https://modelcontextprotocol.io/
