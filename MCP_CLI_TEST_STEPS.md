# MCP Cookie 认证测试步骤

这个文档提供了完整的分步测试指南，验证 MCP Cookie 认证的完整流程。

## 准备工作

确保 cli4agent 已安装：

```bash
cd D:\workspace\cli4agent-master
pip install -e .
```

---

## 测试步骤

### 步骤 1: 启动 MCP 服务器

打开 **终端 1**，运行：

```bash
cd D:\workspace\cli4agent-master
python run_mcp_server_test.py
```

你应该看到：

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

### 步骤 2: 生成 CLI 工具

打开 **终端 2**，运行：

```bash
cd D:\workspace\cli4agent-master

# 生成 CLI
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

### 步骤 3: 安装 CLI

```bash
cd test-mcp-cli

# 安装 CLI
pip install -e .

# 或使用 uv（更快）
uv pip install -e .
```

预期输出：

```
Successfully installed test-mcp-cli-1.0.0
```

---

### 步骤 4: 配置 Cookie 认证

```bash
# 创建配置目录
mkdir -p ~/.config/test-mcp-cli

# 创建配置文件
cat > ~/.config/test-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://localhost:8767",
  "auth_type": "cookie",
  "auth_token": "demo-session-abc123",
  "timeout": 30
}
EOF

# 验证配置文件
cat ~/.config/test-mcp-cli/config.json
```

---

### 步骤 5: 测试 CLI 调用

#### 测试 1: 查看帮助

```bash
test-mcp-cli --help
```

应该显示可用命令：
- test-add
- test-echo
- test-greet

#### 测试 2: 加法工具

```bash
test-mcp-cli --output pretty test-add --a 10 --b 20
```

**预期输出：**

```
{
  "content": [
    {
      "text": "10 + 20 = 30"
    }
  ],
  "isError": false
}
```

**服务器日志（终端 1）：**

```
[MCP] tools/call - Tool: test_add, Args: {'a': 10, 'b': 20}
[MCP] Result: 10 + 20 = 30
```

#### 测试 3: 回显工具

```bash
test-mcp-cli --output pretty test-echo --text "Hello MCP!"
```

**预期输出：**

```
{
  "content": [
    {
      "text": "Echo: Hello MCP!"
    }
  ],
  "isError": false
}
```

#### 测试 4: 问候工具

```bash
test-mcp-cli --output pretty test-greet --name "张三"
```

**预期输出：**

```
{
  "content": [
    {
      "text": "Hello, 张三!"
    }
  ],
  "isError": false
}
```

#### 测试 5: 认证失败（使用无效 session）

```bash
test-mcp-cli --auth-token "invalid-session" --output json test-add --a 1 --b 1
```

**预期输出：**

```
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

## 验证清单

请逐项验证：

### 服务器端（终端 1）

- [x] 服务器成功启动
- [x] 显示服务器 URL 和 Session ID
- [x] 收到 initialize 请求（无认证）
- [x] 收到 tools/list 请求（有认证）
- [x] 收到 tools/call 请求（有认证）
- [x] Cookie 验证正常工作

### CLI 端（终端 2）

- [x] CLI 成功生成
- [x] CLI 成功安装
- [x] 配置文件创建成功
- [x] test-add 工具正常工作
- [x] test-echo 工具正常工作
- [x] test-greet 工具正常工作
- [x] 无效 session 被正确拒绝

---

## 预期结果

如果一切正常，你应该看到：

1. **服务器日志：**
   ```
   [MCP] Initialize request received
   [MCP] tools/list - Auth SUCCESS
   [MCP] tools/call - Tool: test_add, Args: {'a': 10, 'b': 20}
   [MCP] Result: 10 + 20 = 30
   ```

2. **CLI 输出：**
   ```json
   {
     "content": [{"text": "10 + 20 = 30"}],
     "isError": false
   }
   ```

3. **HTTP 请求包含 Cookie header：**
   ```
   Cookie: sessionId=demo-session-abc123
   ```

---

## 故障排除

### 问题 1: CLI 未找到

```bash
# 错误
test-mcp-cli: command not found

# 解决
cd test-mcp-cli
pip install -e .
```

### 问题 2: 生成失败

```bash
# 错误
Error: Unauthorized

# 解决
# 确保服务器正在运行（终端 1）
# 检查服务器 URL 是否正确
```

### 问题 3: 认证失败

```bash
# 错误
{"error": {"code": -32001, "message": "Invalid sessionId"}}

# 解决
# 检查配置文件中的 session ID
# 确保使用正确的 session ID: demo-session-abc123
```

### 问题 4: 连接被拒绝

```bash
# 错误
Connection refused

# 解决
# 确保服务器正在运行
# 检查端口 8767 是否被占用
```

---

## 手动验证 HTTP 请求

如果你想直接测试服务器，使用 curl：

```bash
# 测试 initialize（无需认证）
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'

# 测试 tools/list（需要 Cookie 认证）
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=demo-session-abc123" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}'

# 测试 tools/call（需要 Cookie 认证）
curl -X POST http://localhost:8767 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=demo-session-abc123" \
  -d '{
    "jsonrpc": "2.0",
    "id": 3,
    "method": "tools/call",
    "params": {
      "name": "test_add",
      "arguments": {"a": 5, "b": 3}
    }
  }'
```

---

## 下一步

验证成功后，你可以：

1. ✅ 阅读完整教程：`MCP_COOKIE_AUTH_TUTORIAL.md`
2. ✅ 集成到你自己的项目
3. ✅ 根据需要修改服务器代码
4. ✅ 添加更多工具和功能

---

## 总结

通过这个测试，我们验证了：

- ✅ MCP 服务器支持 Cookie 认证
- ✅ cli4agent 可以从 MCP 服务器生成 CLI
- ✅ 生成的 CLI 支持配置文件认证
- ✅ CLI 正确发送 Cookie header
- ✅ MCP 服务器正确验证 Cookie
- ✅ 工具调用功能正常

**MCP Cookie 认证功能已完全验证可用！** 🎉
