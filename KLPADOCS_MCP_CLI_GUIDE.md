# KLPADocs MCP CLI 生成完整指南

**服务器信息**:
- URL: `http://30.98.143.238/mcp/klpa-docs-mcp`
- Session ID: `763973a8-a2a1-49de-a09f-b48128f3f3b4`
- 认证方式: Cookie (sessionId)

---

## 前提条件

1. **网络环境**: 必须在能够访问 `30.98.143.238` 的网络环境中执行
2. **cli4agent 已安装**: `pip install -e .`
3. **有效的 Session ID**: 确保提供的 Session ID 有效且未过期

---

## 步骤 1: 测试 MCP 服务器连接

在生成 CLI 之前，先测试 MCP 服务器是否可访问：

```bash
# 测试 initialize 请求
curl -X POST "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}'
```

**预期响应**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "serverInfo": {
      "name": "KLPADocs MCP Server",
      "version": "1.0.0"
    },
    "capabilities": {
      "tools": {}
    }
  }
}
```

```bash
# 测试 tools/list 请求
curl -X POST "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}'
```

---

## 步骤 2: 生成 CLI 工具

使用 cli4agent 从 MCP 服务器生成 CLI：

```bash
# 进入 cli4agent 目录
cd D:\workspace\cli4agent-master

# 生成 CLI（带 Cookie 认证）
cli4agent from-mcp \
  --mcp-url "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  --auth-type cookie \
  --auth-token "763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  --output klpa-docs-cli \
  --timeout 60
```

**参数说明**:
- `--mcp-url`: MCP 服务器完整 URL（包含 sessionId 参数）
- `--auth-type cookie`: 指定使用 Cookie 认证
- `--auth-token`: Session ID 值
- `--output`: 输出目录名称
- `--timeout 60`: 连接超时 60 秒（适合内网环境）

**预期输出**:
```
Connecting to MCP server: http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=...
Found N tools
Generating CLI to: klpa-docs-cli
[OK] Generated CLI: klpa-docs-cli
  Location: klpa-docs-cli
```

---

## 步骤 3: 安装生成的 CLI

```bash
# 进入生成的 CLI 目录
cd klpa-docs-cli

# 使用 pip 安装
pip install -e .

# 或使用 uv（更快）
uv pip install -e .
```

**预期输出**:
```
Successfully installed klpa-docs-cli-1.0.0
```

---

## 步骤 4: 配置 Cookie 认证

### Windows 配置

```powershell
# PowerShell 配置
$config = @{
    base_url = "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4"
    auth_type = "cookie"
    auth_token = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
    timeout = 60
} | ConvertTo-Json

# 创建配置目录
$configDir = "$env:APPDATA\klpa_docs_cli"
New-Item -ItemType Directory -Force -Path $configDir

# 保存配置文件
$config | Out-File -FilePath "$configDir\config.json" -Encoding UTF8

# 验证配置
cat "$env:APPDATA\klpa_docs_cli\config.json"
```

### Linux/macOS 配置

```bash
# 创建配置目录
mkdir -p ~/.config/klpa_docs_cli

# 创建配置文件
cat > ~/.config/klpa_docs_cli/config.json << 'EOF'
{
  "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "auth_type": "cookie",
  "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "timeout": 60
}
EOF

# 验证配置
cat ~/.config/klpa_docs_cli/config.json
```

**配置文件格式**:
```json
{
  "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "auth_type": "cookie",
  "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "timeout": 60
}
```

---

## 步骤 5: 使用 CLI 工具

### 查看帮助

```bash
# 查看主帮助
klpa-docs-cli --help

# 查看可用工具列表
klpa-docs-cli --help
```

### 基本使用

```bash
# 调用工具（示例）
klpa-docs-cli --output pretty <tool-name> --arg value

# JSON 格式输出
klpa-docs-cli --output json <tool-name> --arg value

# Pretty 格式输出
klpa-docs-cli --output pretty <tool-name> --arg value
```

### 查看具体工具帮助

```bash
# 查看工具参数
klpa-docs-cli <tool-name> --help
```

---

## 步骤 6: 验证 HTTP 请求

生成的 CLI 会自动发送如下格式的 HTTP 请求：

```http
POST /mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4 HTTP/1.1
Host: 30.98.143.238
Content-Type: application/json
Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4

{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "<tool-name>", "arguments": {...}}}
```

使用 curl 验证请求格式：

```bash
curl -v -X POST "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -d '{"jsonrpc": "2.0", "id": 99, "method": "tools/call", "params": {"name": "<tool-name>", "arguments": {}}}'
```

---

## 完整工作流程脚本

### Windows PowerShell 脚本

```powershell
# klpa-docs-cli-setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "========================================"  -ForegroundColor Cyan
Write-Host "  KLPADocs MCP CLI Setup"  -ForegroundColor Cyan
Write-Host "========================================"  -ForegroundColor Cyan
Write-Host ""

# 配置参数
$MCP_SERVER_URL = "http://30.98.143.238/mcp/klpa-docs-mcp"
$SESSION_ID = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
$CLI_NAME = "klpa-docs-cli"
$WORKSPACE = "D:\workspace\cli4agent-master"

try {
    # 1. 生成 CLI
    Write-Host "[1/5] Generating CLI..." -ForegroundColor Green
    cd $WORKSPACE
    cli4agent from-mcp `
        --mcp-url "$MCP_SERVER_URL?sessionId=$SESSION_ID" `
        --auth-type cookie `
        --auth-token $SESSION_ID `
        --output $CLI_NAME `
        --timeout 60

    # 2. 安装 CLI
    Write-Host "[2/5] Installing CLI..." -ForegroundColor Green
    cd $CLI_NAME
    pip install -e .

    # 3. 配置认证
    Write-Host "[3/5] Configuring authentication..." -ForegroundColor Green
    $config = @{
        base_url = "$MCP_SERVER_URL?sessionId=$SESSION_ID"
        auth_type = "cookie"
        auth_token = $SESSION_ID
        timeout = 60
    } | ConvertTo-Json

    $configDir = "$env:APPDATA\klpa_docs_cli"
    New-Item -ItemType Directory -Force -Path $configDir | Out-Null
    $config | Out-File -FilePath "$configDir\config.json" -Encoding UTF8

    # 4. 验证配置
    Write-Host "[4/5] Verifying configuration..." -ForegroundColor Green
    cat "$env:APPDATA\klpa_docs_cli\config.json"

    # 5. 测试 CLI
    Write-Host "[5/5] Testing CLI..." -ForegroundColor Green
    & $CLI_NAME --help

    Write-Host ""
    Write-Host "========================================"  -ForegroundColor Cyan
    Write-Host "  Setup completed successfully!"  -ForegroundColor Cyan
    Write-Host "========================================"  -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage examples:" -ForegroundColor Yellow
    Write-Host "  $CLI_NAME --help"
    Write-Host "  $CLI_NAME <tool-name> --arg value"
    Write-Host ""

} catch {
    Write-Host "Error: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
```

### Bash 脚本 (Linux/macOS)

```bash
#!/bin/bash
# klpa-docs-cli-setup.sh

set -e

echo "========================================"
echo "  KLPADocs MCP CLI Setup"
echo "========================================"
echo ""

# 配置参数
MCP_SERVER_URL="http://30.98.143.238/mcp/klpa-docs-mcp"
SESSION_ID="763973a8-a2a1-49de-a09f-b48128f3f3b4"
CLI_NAME="klpa-docs-cli"
WORKSPACE="$HOME/workspace/cli4agent-master"

# 1. 生成 CLI
echo "[1/5] Generating CLI..."
cd $WORKSPACE
cli4agent from-mcp \
  --mcp-url "$MCP_SERVER_URL?sessionId=$SESSION_ID" \
  --auth-type cookie \
  --auth-token "$SESSION_ID" \
  --output $CLI_NAME \
  --timeout 60

# 2. 安装 CLI
echo "[2/5] Installing CLI..."
cd $CLI_NAME
pip install -e .

# 3. 配置认证
echo "[3/5] Configuring authentication..."
mkdir -p ~/.config/klpa_docs_cli
cat > ~/.config/klpa_docs_cli/config.json << EOF
{
  "base_url": "$MCP_SERVER_URL?sessionId=$SESSION_ID",
  "auth_type": "cookie",
  "auth_token": "$SESSION_ID",
  "timeout": 60
}
EOF

# 4. 验证配置
echo "[4/5] Verifying configuration..."
cat ~/.config/klpa_docs_cli/config.json

# 5. 测试 CLI
echo "[5/5] Testing CLI..."
$CLI_NAME --help

echo ""
echo "========================================"
echo "  Setup completed successfully!"
echo "========================================"
echo ""
echo "Usage examples:"
echo "  $CLI_NAME --help"
echo "  $CLI_NAME <tool-name> --arg value"
echo ""
```

---

## 故障排除

### 问题 1: 连接超时

**错误**: `Connection timeout` 或 `Failed to connect to server`

**原因**: MCP 服务器地址 `30.98.143.238` 是内网地址，只能在特定网络环境中访问。

**解决方案**:
1. 确认你在能够访问该 MCP 服务器的网络环境中
2. 检查网络连接：`ping 30.98.143.238`
3. 检查防火墙设置
4. 确认 MCP 服务器正在运行

### 问题 2: 401 Unauthorized

**错误**: `HTTP error: 401 Unauthorized`

**原因**: Session ID 无效或已过期。

**解决方案**:
1. 检查配置文件中的 Session ID 是否正确
2. 使用 curl 测试 Session ID 是否有效：
   ```bash
   curl -X POST "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
     -H "Content-Type: application/json" \
     -H "Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
     -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list"}'
   ```
3. 获取新的 Session ID
4. 更新配置文件

### 问题 3: 生成失败

**错误**: `Error: Unauthorized` 或 `Error: Connection error`

**原因**: 生成 CLI 时无法连接到 MCP 服务器或认证失败。

**解决方案**:
1. 先使用 curl 测试 MCP 服务器连接
2. 确认 Session ID 有效
3. 增加 `--timeout` 值：`--timeout 120`
4. 检查 MCP 服务器日志

### 问题 4: CLI 调用失败

**错误**: `Unknown tool` 或 `Invalid arguments`

**原因**: 工具名称或参数不正确。

**解决方案**:
1. 查看可用工具：`klpa-docs-cli --help`
2. 查看工具帮助：`klpa-docs-cli <tool-name> --help`
3. 参考 MCP 服务器文档
4. 使用 `--output json` 查看详细错误信息

### 问题 5: 配置文件未生效

**错误**: CLI 仍然提示未认证或连接错误。

**原因**: 配置文件路径或格式错误。

**解决方案**:
1. 检查配置文件路径：
   - Windows: `%APPDATA%\klpa_docs_cli\config.json`
   - Linux/macOS: `~/.config/klpa_docs_cli/config.json`
2. 验证 JSON 格式：
   ```bash
   # 检查 JSON 格式是否正确
   python -c "import json; print(json.dumps(json.load(open('config.json')), indent=2))"
   ```
3. 重新创建配置文件
4. 使用绝对路径配置

---

## 验证清单

完成以下检查确保一切正常：

- [ ] 能够 ping 通 MCP 服务器 (30.98.143.238)
- [ ] initialize 请求成功返回
- [ ] tools/list 请求返回可用工具列表
- [ ] CLI 生成成功
- [ ] CLI 安装成功
- [ ] 配置文件创建成功
- [ ] `klpa-docs-cli --help` 显示帮助信息
- [ ] 能够调用至少一个工具
- [ ] Cookie header 正确发送
- [ ] 认证成功，无 401 错误

---

## 实际应用场景

### 场景 1: 文档查询工具

假设 KLPADocs MCP 提供文档查询功能：

```bash
# 搜索文档
klpa-docs-cli search-docs --query "MCP protocol" --limit 10

# 获取文档详情
klpa-docs-cli get-doc --doc-id "12345"

# 列出所有文档分类
klpa-docs-cli list-categories --output pretty
```

### 场景 2: 集成到工作流

```bash
# 在 CI/CD 流程中使用
klpa-docs-cli validate-docs --doc-path ./docs/api.md

# 在开发脚本中使用
for file in docs/*.md; do
    klpa-docs-cli --output json analyze-doc --doc-path "$file"
done
```

### 场景 3: 批量操作

```bash
# 批量更新文档
find docs/ -name "*.md" -exec klpa-docs-cli update-doc --doc-path {} \;

# 批量验证
klpa-docs-cli --output json validate-all-docs | jq '.results[] | select(.status == "error")'
```

---

## 总结

通过本指南，你已经学会了：

1. ✅ 从真实 MCP 服务器生成 CLI（带 Cookie 认证）
2. ✅ 配置跨平台认证管理
3. ✅ 使用生成的 CLI 工具
4. ✅ 排除常见网络和认证问题
5. ✅ 集成到实际工作流程

**关键要点**:
- 必须在能访问 MCP 服务器的网络环境中执行
- Session ID 必须有效且未过期
- 配置文件路径因操作系统而异
- Cookie 认证自动处理，无需手动添加 header

**下一步**:
- 在你的网络环境中运行上述命令
- 根据实际可用工具调整使用方式
- 集成到你的开发和部署流程中

**获取帮助**:
- CLI 帮助: `klpa-docs-cli --help`
- cli4agent 文档: `README.md`, `MCP_QUICK_START.md`
- 问题反馈: GitHub Issues
