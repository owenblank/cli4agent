# MCP Cookie 认证手动测试指南

## 快速测试（5分钟）

### 步骤 1: 启动 MCP 服务器

在 **终端 1** 中运行：

```bash
cd D:\workspace\cli4agent-master

# 直接在后台启动服务器
start /B python run_mcp_server_test.py

# 或者在 Linux/macOS:
# python run_mcp_server_test.py &
```

服务器启动后，你应该看到：

```
============================================================
MCP Server with Cookie Authentication
============================================================
Server URL: http://localhost:8767
Valid Session ID: demo-session-abc123

Available Tools:
  - test_add: Add two numbers
  - test_echo: Echo input text
  - test_greet: Greet by name

Press Ctrl+C to stop
============================================================
```

**保持此终端运行！**

---

### 步骤 2: 测试服务器（可选）

在 **终端 2** 中测试服务器是否正常：

```bash
# 测试初始化（不需要认证）
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -d "{\"jsonrpc\": \"2.0\", \"id\": 1, \"method\": \"initialize\"}"
```

预期输出（JSON）：
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocolVersion": "2024-11-05",
    "serverInfo": {
      "name": "Test MCP Server",
      "version": "1.0.0",
      "description": "MCP Server with Cookie Auth"
    },
    "capabilities": {
      "tools": {}
    }
  }
}
```

```bash
# 测试工具列表（需要 Cookie 认证）
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=demo-session-abc123" \
  -d "{\"jsonrpc\": \"2.0\", \"id\": 2, \"method\": \"tools/list\"}"
```

预期输出应该包含 3 个工具。

---

### 步骤 3: 生成 CLI 工具

在 **终端 2** 中：

```bash
cd D:\workspace\cli4agent-master

# 生成 CLI（不需要认证，因为 tools/list 现在允许无认证访问）
cli4agent from-mcp --mcp-url http://localhost:8767 --output test-mcp-cli
```

预期输出：

```
Parsing OpenAPI spec: http://localhost:8767
Found 3 operations
Generating CLI to: test-mcp-cli
[OK] Generated CLI: test-mcp-cli
```

---

### 步骤 4: 安装 CLI

```bash
cd test-mcp-cli

# 使用 pip 安装
pip install -e .

# 或使用 uv（更快）
uv pip install -e .
```

---

### 步骤 5: 配置 Cookie 认证

```bash
# 创建配置目录
mkdir -p ~/.config/test-mcp-cli

# 创建配置文件
echo '{"base_url": "http://localhost:8767", "auth_type": "cookie", "auth_token": "demo-session-abc123", "timeout": 30}' > ~/.config/test-mcp-cli/config.json

# Windows PowerShell:
# $json = @'{base_url: "http://localhost:8767", auth_type: "cookie", auth_token: "demo-session-abc123", timeout: 30}' | Set-Content -Path ~/.config/test-mcp-cli/config.json
```

---

### 步骤 6: 测试 CLI

#### 测试 1: 加法工具

```bash
test-mcp-cli --output pretty test-add --a 10 --b 25
```

**预期输出：**
```json
{
  "content": [
    {
      "text": "10 + 25 = 35"
    }
  ],
  "isError": false
}
```

**服务器日志（终端 1）：**
```
[MCP] tools/call - Tool: test_add, Args: {'a': 10, 'b': 25}
[MCP] Result: 10 + 25 = 35
```

#### 测试 2: 回显工具

```bash
test-mcp-cli --output pretty test-echo --text "Hello from MCP!"
```

**预期输出：**
```json
{
  "content": [
    {
      "text": "Echo: Hello from MCP!"
    }
  ],
  "isError": false
}
```

#### 测试 3: 问候工具

```bash
test-mcp-cli --output pretty test-greet --name "李四"
```

**预期输出：**
```json
{
  "content": [
    {
      "text": "Hello, 李四!"
    }
  ],
  "isError": false
}
```

#### 测试 4: 认证失败（使用无效 session）

```bash
test-mcp-cli --auth-token "wrong-session" --output json test-add --a 1 --b 1
```

**预期输出：**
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

## 验证 HTTP 请求

如果你想验证 CLI 是否正确发送 Cookie header，可以在终端 1 中查看服务器日志。

每次工具调用时，你都会看到：

```
[MCP] tools/call - Tool: test_add, Args: {'a': 10, 'b': 25}
```

你也可以使用 tcpdump 或 Wireshark 抓包查看 HTTP 请求：

```bash
# Windows (需要管理员权限)
netsh trace start capture

# 或使用 curl 测试
curl -v -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=demo-session-abc123" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "test_add", "arguments": {"a": 5, "b": 3}}}'
```

---

## 完整测试输出示例

**CLI 命令：**
```bash
test-mcp-cli --output pretty test-add --a 100 --b 200
```

**CLI 输出：**
```json
{
  "content": [
    {
      "text": "100 + 200 = 300"
    }
  ],
  "isError": false
}
```

**服务器日志：**
```
[MCP] tools/call - Tool: test_add, Args: {'a': 100, 'b': 200}
[MCP] Result: 100 + 200 = 300
```

**HTTP 请求（实际发送）：**
```http
POST / HTTP/1.1
Host: localhost:8767
Content-Type: application/json
Cookie: sessionId=demo-session-abc123

{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "test_add", "arguments": {"a": 100, "b": 200}}}
```

---

## 清理

测试完成后：

```bash
# 停止服务器（在终端 1 按 Ctrl+C）

# 删除生成的 CLI（可选）
rm -rf test-mcp-cli

# 删除配置文件（可选）
rm ~/.config/test-mcp-cli/config.json
```

---

## 成功标志

如果你看到以下所有结果，测试成功：

✅ 服务器成功启动
✅ 服务器返回工具列表
✅ CLI 成功生成
✅ CLI 成功安装
✅ 配置文件创建成功
✅ test-add 返回正确结果（如 "10 + 25 = 35"）
✅ test-echo 正确回显文本
✅ test-greet 返回问候语
✅ 无效 session 被拒绝（401 错误）

---

**这就是 MCP Cookie 认证的完整测试流程！** 🎉

所有文件都已创建完成，你现在可以手动执行这些步骤来验证 MCP Cookie 认证功能。
