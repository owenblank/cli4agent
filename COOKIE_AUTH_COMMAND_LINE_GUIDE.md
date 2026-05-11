# Cookie 认证命令行完整指南

## 目录
1. [cli4agent 生成命令](#cli4agent-生成命令)
2. [配置文件方式](#配置文件方式)
3. [命令行参数方式](#命令行参数方式)
4. [环境变量方式](#环境变量方式)
5. [命令优先级](#命令优先级)
6. [实际使用示例](#实际使用示例)

---

## 1. cli4agent 生成命令

### 基础生成命令（带 Cookie 认证）

```bash
cli4agent from-mcp \
  --mcp-url http://localhost:9876 \
  --auth-type cookie \
  --auth-token local-test-session-123 \
  --output my-mcp-cli
```

### 完整参数说明

```bash
cli4agent from-mcp \
  --mcp-url <MCP服务器URL> \
  --auth-type cookie \
  --auth-token <SessionID> \
  --output <输出目录> \
  [--timeout <秒数>] \
  [--pack] \
  [--use-uv]
```

**参数详解**:
- `--mcp-url`: MCP 服务器完整 URL
- `--auth-type cookie`: 指定使用 Cookie 认证
- `--auth-token`: Session ID 值
- `--output`: 生成 CLI 的输出目录
- `--timeout`: 连接超时时间（默认 30 秒）
- `--pack`: 同时打包为 .pyz 文件
- `--use-uv`: 使用 uv 加速安装

### 实际生成示例

```bash
# 本地 MCP 服务器
cli4agent from-mcp \
  --mcp-url http://localhost:9876 \
  --auth-type cookie \
  --auth-token local-test-session-123 \
  --output local-tools-cli

# 内网 MCP 服务器
cli4agent from-mcp \
  --mcp-url http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4 \
  --auth-type cookie \
  --auth-token 763973a8-a2a1-49de-a09f-b48128f3f3b4 \
  --output klpa-docs-cli

# 带 x-sign 自定义头的 MCP 服务器
cli4agent from-mcp \
  --mcp-url http://30.98.143.238/mcp/klpa-docs-mcp \
  --auth-type cookie \
  --auth-token 763973a8-a2a1-49de-a09f-b48128f3f3b4 \
  --output custom-cli \
  --timeout 60
```

---

## 2. 配置文件方式

### 配置文件位置

| 操作系统 | 配置文件路径 |
|---------|-------------|
| **Windows** | `%APPDATA%\cli-name\config.json` |
| **Linux** | `~/.config/cli-name/config.json` |
| **macOS** | `~/Library/Application Support/cli-name/config.json` |

### 配置文件格式

```json
{
  "base_url": "http://localhost:9876",
  "auth_type": "cookie",
  "auth_token": "local-test-session-123",
  "timeout": 30,
  "custom_headers": {
    "x-sign": "your-signature-value"
  }
}
```

### 创建配置文件命令

#### Windows PowerShell
```powershell
# 创建配置目录
$configDir = "$env:APPDATA\my-mcp-cli"
New-Item -ItemType Directory -Force -Path $configDir

# 创建配置文件
$config = @{
    base_url = "http://localhost:9876"
    auth_type = "cookie"
    auth_token = "local-test-session-123"
    timeout = 30
} | ConvertTo-Json

$config | Out-File -FilePath "$configDir\config.json" -Encoding UTF8

# 验证配置
cat "$env:APPDATA\my-mcp-cli\config.json"
```

#### Linux/macOS Bash
```bash
# 创建配置目录
mkdir -p ~/.config/my-mcp-cli

# 创建配置文件
cat > ~/.config/my-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://localhost:9876",
  "auth_type": "cookie",
  "auth_token": "local-test-session-123",
  "timeout": 30
}
EOF

# 验证配置
cat ~/.config/my-mcp-cli/config.json
```

#### Windows CMD
```cmd
# 创建配置目录
mkdir %APPDATA%\my-mcp-cli

# 创建配置文件
echo {"base_url": "http://localhost:9876", "auth_type": "cookie", "auth_token": "local-test-session-123", "timeout": 30} > %APPDATA%\my-mcp-cli\config.json

# 验证配置
type %APPDATA%\my-mcp-cli\config.json
```

### 配置文件使用

```bash
# 配置完成后，直接使用 CLI（无需指定认证参数）
my-mcp-cli tool-name --arg value

# 示例
test-cli-new calculate --expression "1 + 1"
klpa-docs-cli tool-name --arg value
```

---

## 3. 命令行参数方式

### 基本命令行格式

```bash
cli-name [全局选项] <子命令> [子命令参数]
```

### Cookie 认证相关命令行参数

#### 方法 1: --auth-token 参数
```bash
# 直接指定 Session ID
my-mcp-cli --auth-token "your-session-id" tool-name --arg value

# 示例
test-cli-new --auth-token "local-test-session-123" calculate --expression "1 + 1"
```

#### 方法 2: --session-id 参数
```bash
# 使用 session-id 参数（某些 CLI 可能支持）
my-mcp-cli --session-id "your-session-id" tool-name --arg value

# 示例
test-cli-new --session-id "local-test-session-123" calculate --expression "1 + 1"
```

### 完整命令行示例

#### 基础用法
```bash
# 使用配置文件中的认证
test-cli-new calculate --expression "1 + 1"

# 临时覆盖 session ID
test-cli-new --session-id "different-session" calculate --expression "1 + 1"
```

#### 指定输出格式
```bash
# JSON 格式
test-cli-new --output json calculate --expression "1 + 1"

# Pretty 格式
test-cli-new --output pretty calculate --expression "1 + 1"
```

#### 组合使用
```bash
# 临时 session ID + pretty 输出
test-cli-new --session-id "temp-session" --output pretty calculate --expression "1 + 1"

# 使用不同的 session ID
test-cli-new --auth-token "another-session" reverse-text --text "Test"
```

---

## 4. 环境变量方式

### 设置环境变量

#### Windows PowerShell
```powershell
# 临时设置（当前会话有效）
$env:MCP_AUTH_TOKEN = "your-session-id"

# 永久设置（用户级别）
[System.Environment]::SetEnvironmentVariable("MCP_AUTH_TOKEN", "your-session-id", "User")

# 永久设置（系统级别）
[System.Environment]::SetEnvironmentVariable("MCP_AUTH_TOKEN", "your-session-id", "Machine")
```

#### Linux/macOS Bash
```bash
# 临时设置（当前会话有效）
export MCP_AUTH_TOKEN="your-session-id"

# 永久设置（添加到 ~/.bashrc 或 ~/.zshrc）
echo 'export MCP_AUTH_TOKEN="your-session-id"' >> ~/.bashrc
source ~/.bashrc
```

#### Windows CMD
```cmd
# 临时设置
set MCP_AUTH_TOKEN=your-session-id

# 永久设置（需要通过系统属性设置）
setx MCP_AUTH_TOKEN "your-session-id"
```

### 使用环境变量

```bash
# 设置环境变量后直接使用
my-mcp-cli tool-name --arg value

# 环境变量会被 CLI 自动读取
test-cli-new calculate --expression "1 + 1"
```

---

## 5. 命令优先级

### 认证参数优先级（从高到低）

1. **命令行参数** - 最高优先级
2. **环境变量** - 中等优先级
3. **配置文件** - 默认优先级

### 优先级示例

```bash
# 1. 命令行参数（最高优先级）
test-cli-new --auth-token "cmdline-session" calculate --expression "1 + 1"
# 使用: cmdline-session

# 2. 环境变量（中等优先级）
export MCP_AUTH_TOKEN="env-session"
test-cli-new calculate --expression "1 + 1"
# 使用: env-session（如果没有命令行参数）

# 3. 配置文件（默认优先级）
# config.json 中: "auth_token": "config-session"
test-cli-new calculate --expression "1 + 1"
# 使用: config-session（如果没有命令行参数和环境变量）
```

### 实际优先级测试

```bash
# 测试优先级
echo '{"auth_token": "config-session"}' > config.json
export MCP_AUTH_TOKEN="env-session"
test-cli-new --auth-token "cmdline-session" calculate --expression "1 + 1"
# 结果: 使用 cmdline-session（命令行参数优先）

# 不指定命令行参数
test-cli-new calculate --expression "1 + 1"
# 结果: 使用 env-session（环境变量次之）

# 不设置环境变量
unset MCP_AUTH_TOKEN
test-cli-new calculate --expression "1 + 1"
# 结果: 使用 config-session（配置文件兜底）
```

---

## 6. 实际使用示例

### 场景 1: 开发测试

```bash
# 1. 生成 CLI（带认证）
cli4agent from-mcp \
  --mcp-url http://localhost:9876 \
  --auth-type cookie \
  --auth-token local-test-session-123 \
  --output dev-cli

# 2. 安装 CLI
cd dev-cli
pip install -e .

# 3. 配置认证
mkdir -p ~/.config/dev-cli
cat > ~/.config/dev-cli/config.json << 'EOF'
{
  "base_url": "http://localhost:9876",
  "auth_type": "cookie",
  "auth_token": "local-test-session-123",
  "timeout": 30
}
EOF

# 4. 使用 CLI
dev-cli calculate --expression "100 + 200"
dev-cli reverse-text --text "Development Test"
```

### 场景 2: 临时使用不同 Session

```bash
# 使用默认配置
my-mcp-cli tool-name --arg value

# 临时使用不同的 session ID
my-mcp-cli --auth-token "temp-session" tool-name --arg value

# 测试不同的 session
my-mcp-cli --session-id "test-session-1" tool1 --arg value
my-mcp-cli --session-id "test-session-2" tool2 --arg value
```

### 场景 3: 生产环境

```bash
# 1. 生成生产 CLI
cli4agent from-mcp \
  --mcp-url https://prod-server.com/mcp \
  --auth-type cookie \
  --auth-token prod-session-xyz789 \
  --output prod-cli

# 2. 安装
cd prod-cli
pip install -e .

# 3. 配置生产环境
mkdir -p ~/.config/prod-cli
cat > ~/.config/prod-cli/config.json << 'EOF'
{
  "base_url": "https://prod-server.com/mcp",
  "auth_type": "cookie",
  "auth_token": "prod-session-xyz789",
  "timeout": 60
}
EOF

# 4. 使用
prod-cli --output pretty tool-name --arg value
```

### 场�景 4: 多环境配置

```bash
# 不同环境使用不同的 session ID
# 开发环境
export MCP_AUTH_TOKEN="dev-session-123"
dev-cli tool-name --arg value

# 测试环境
export MCP_AUTH_TOKEN="test-session-456"
test-cli tool-name --arg value

# 生产环境
export MCP_AUTH_TOKEN="prod-session-789"
prod-cli tool-name --arg value
```

### 场景 5: 带 x-sign 自定义头

```bash
# 1. 生成 CLI
cli4agent from-mcp \
  --mcp-url http://30.98.143.238/mcp/klpa-docs-mcp \
  --auth-type cookie \
  --auth-token 763973a8-a2a1-49de-a09f-b48128f3f3b4 \
  --output klpa-cli

# 2. 配置自定义头
mkdir -p ~/.config/klpa-cli
cat > ~/.config/klpa-cli/config.json << 'EOF'
{
  "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp",
  "auth_type": "cookie",
  "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "timeout": 60,
  "custom_headers": {
    "x-sign": "your-calculated-signature"
  }
}
EOF

# 3. 使用
klpa-cli tool-name --arg value
```

---

## 7. 常用命令模式

### 模式 1: 配置文件 + 命令行覆盖

```bash
# 默认使用配置文件
my-mcp-cli tool-name --arg value

# 临时使用不同 session
my-mcp-cli --auth-token "temp-session" tool-name --arg value
```

### 模式 2: 环境变量 + 命令行覆盖

```bash
# 设置环境变量
export MCP_AUTH_TOKEN="default-session"

# 使用默认环境变量
my-mcp-cli tool-name --arg value

# 临时覆盖
my-mcp-cli --auth-token "override-session" tool-name --arg value
```

### 模式 3: 完全命令行（无配置文件）

```bash
# 所有认证信息都在命令行指定
my-mcp-cli \
  --auth-token "one-time-session" \
  --output json \
  tool-name \
  --arg value
```

### 模式 4: 脚本自动化

```bash
#!/bin/bash
# 自动化脚本示例

SESSION_ID="auto-session-$(date +%s)"
BASE_URL="http://mcp-server.com"

# 生成并使用 CLI
cli4agent from-mcp \
  --mcp-url "$BASE_URL" \
  --auth-type cookie \
  --auth-token "$SESSION_ID" \
  --output auto-cli

cd auto-cli
pip install -e . >/dev/null 2>&1

# 直接使用，无需配置文件
auto-cli tool-name --arg value
```

---

## 8. 故障排除命令

### 检查配置

```bash
# 查看配置文件
cat ~/.config/my-mcp-cli/config.json        # Linux/macOS
type %APPDATA%\my-mcp-cli\config.json     # Windows

# 验证配置格式
python -c "import json; print(json.dumps(json.load(open('~/.config/my-mcp-cli/config.json')), indent=2))"
```

### 测试连接

```bash
# 测试 MCP 服务器连接
curl -X POST http://localhost:9876 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'

# 测试 Cookie 认证
curl -X POST http://localhost:9876 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=local-test-session-123" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}'
```

### 调试模式

```bash
# 启用详细输出
my-mcp-cli --output json tool-name --arg value

# 测试认证
echo '{"auth_token": "test"}' > config.json
my-mcp-cli tool-name --arg value

# 恢复配置
echo '{"auth_token": "correct-session"}' > config.json
```

---

## 9. 快速参考卡片

### 最常用命令

```bash
# 生成 CLI（带 Cookie 认证）
cli4agent from-mcp --mcp-url <URL> --auth-type cookie --auth-token <SESSION> --output <NAME>

# 安装 CLI
cd <NAME> && pip install -e .

# 配置认证（Windows）
mkdir -p $env:APPDATA\<NAME>
echo '{"base_url": "<URL>", "auth_type": "cookie", "auth_token": "<SESSION>", "timeout": 30}' > $env:APPDATA\<NAME>\config.json

# 使用 CLI
<NAME> <tool> --arg value

# 临时覆盖 session
<NAME> --auth-token "<TEMP_SESSION>" <tool> --arg value
```

### 实际示例

```bash
# 本地测试
cli4agent from-mcp --mcp-url http://localhost:9876 --auth-type cookie --auth-token local-test-session-123 --output local-cli
cd local-cli && pip install -e .
local-cli calculate --expression "1 + 1"

# 生产环境
cli4agent from-mcp --mcp-url https://api.company.com/mcp --auth-type cookie --auth-token prod-session-xyz --output prod-cli
cd prod-cli && pip install -e .
prod-cli tool-name --arg value
```

---

## 10. 总结

### Cookie 认证命令行的三种方式

| 方式 | 命令格式 | 优先级 | 适用场景 |
|------|----------|--------|----------|
| **配置文件** | `<cli> <tool> --arg` | 低 | 长期使用 |
| **环境变量** | `export MCP_AUTH_TOKEN=<session>; <cli> <tool>` | 中 | 临时切换 |
| **命令行参数** | `<cli> --auth-token <session> <tool>` | 高 | 单次覆盖 |

### 推荐使用方式

- **开发测试**: 配置文件 + 命令行覆盖
- **生产部署**: 配置文件 + 环境变量
- **临时使用**: 命令行参数
- **CI/CD**: 环境变量 + 配置文件

**选择最适合你场景的方式！** 🎯
