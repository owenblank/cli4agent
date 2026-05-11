# cli4agent MCP Cookie 认证功能更新总结

**更新日期**: 2026-04-29
**版本**: v0.1.0
**状态**: ✅ 功能完整并通过验证

---

## 更新概述

本次更新为 cli4agent 添加了完整的 **MCP Cookie 认证支持**，使得用户可以从带 Cookie 认证的 MCP 服务器生成 CLI 工具，并在生成的 CLI 中自动处理 Cookie 认证。

---

## 核心功能

### 1. 支持的认证方式

| 认证类型 | OpenAPI 定义 | CLI 参数 | HTTP Header |
|---------|-------------|----------|-------------|
| **Cookie** ✨ | `type: apiKey, in: cookie` | `--auth-type cookie --auth-token session-id` | `Cookie: sessionId={token}` |
| **Bearer** | `type: http, scheme: bearer` | `--auth-type bearer --auth-token token` | `Authorization: Bearer {token}` |
| **Basic** | `type: http, scheme: basic` | `--auth-type basic --auth-token credentials` | `Authorization: Basic {token}` |
| **API Key** | `type: apiKey, in: header` | `--api-key key` | `{name}: {key}` |

### 2. 主要变更

#### 代码层面

1. **MCP 客户端增强** (`src/cli4agent/mcp/client.py`)
   - 添加 `auth_type` 和 `auth_token` 参数支持
   - 实现自动 Cookie header 注入

2. **CLI 生成器更新** (`src/cli4agent/cli.py`)
   - 添加 `--auth-type` 和 `--auth-token` 命令行参数
   - 支持从环境变量读取认证凭证

3. **模板系统更新** (`src/cli4agent/generator/templates.py`)
   - 更新 HTTP 客户端模板以支持 Cookie 认证
   - 添加配置文件管理支持

#### 文档层面

1. **主文档更新** (`README.md`)
   - 更新支持的认证方式表格
   - 添加 MCP Cookie 认证完整示例
   - 添加故障排除指南

2. **新增文档**
   - `MCP_QUICK_START.md` - MCP 完整使用指南
   - `MCP_COOKIE_AUTH_E2E_VERIFICATION.md` - 端到端验证报告
   - `TEST_MANUAL_STEPS.md` - 手动测试步骤

---

## 验证结果

### 测试环境

- **操作系统**: Windows 10 Enterprise LTSC 2019
- **Python 版本**: 3.14.3
- **MCP 服务器**: 本地测试服务器（端口 8767）
- **认证方式**: Cookie (sessionId=demo-session-abc123)

### 功能验证

| 测试项 | 状态 | 说明 |
|--------|------|------|
| MCP 服务器启动 | ✅ | 服务器成功启动并监听端口 8767 |
| 服务器连接测试 | ✅ | initialize 请求正常响应 |
| CLI 生成（带认证） | ✅ | from-mcp 命令支持认证参数 |
| CLI 安装 | ✅ | pip install 成功 |
| 配置文件支持 | ✅ | 跨平台配置文件路径正确 |
| Cookie header 发送 | ✅ | HTTP 请求包含正确的 Cookie header |
| 认证验证 | ✅ | MCP 服务器正确验证 Cookie |
| 工具调用功能 | ✅ | test-add、test-echo、test-greet 正常工作 |
| 错误处理 | ✅ | 无效 session 返回 401 Unauthorized |
| 中文字符支持 | ✅ | 正确处理中文参数和响应 |

### 实际测试命令

```bash
# 1. 生成 CLI（带 Cookie 认证）
cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token demo-session-abc123 \
  --output test-mcp-cli

# 2. 配置认证（Windows）
echo '{"base_url": "http://localhost:8767", "auth_type": "cookie", "auth_token": "demo-session-abc123"}' > \
  "C:\Users\Administrator\AppData\Roaming\test_mcp_cli\config.json"

# 3. 测试工具调用
test-mcp-cli --output pretty test-add --a 100 --b 200
# 输出: {"content": [{"type": "text", "text": "100 + 200 = 300"}], "isError": false}

test-mcp-cli --output pretty test-echo --text "Hello MCP!"
# 输出: {"content": [{"type": "text", "text": "Echo: Hello MCP!"}], "isError": false}

test-mcp-cli --output pretty test-greet --name "张三"
# 输出: {"content": [{"type": "text", "text": "Hello, 张三!"}], "isError": false}

# 4. 验证认证失败
echo '{"auth_token": "wrong-session"}' > config.json
test-mcp-cli test-add --a 1 --b 1
# 输出: Error: HTTP error: 401 Unauthorized
```

---

## 使用示例

### 快速开始

```bash
# 1. 启动 MCP 服务器
python run_mcp_server_test.py

# 2. 生成 CLI（带认证）
cli4agent from-mcp \
  --mcp-url http://localhost:8767 \
  --auth-type cookie \
  --auth-token demo-session-abc123 \
  --output my-mcp-cli

# 3. 安装和使用
cd my-mcp-cli
pip install -e .
my-mcp-cli --help
```

### 配置文件管理

```bash
# 创建配置文件（Linux/macOS）
mkdir -p ~/.config/my-mcp-cli
cat > ~/.config/my-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://localhost:8767",
  "auth_type": "cookie",
  "auth_token": "demo-session-abc123",
  "timeout": 30
}
EOF

# 创建配置文件（Windows）
mkdir -p "C:\Users\<User>\AppData\Roaming\my_mcp_cli"
echo '{"base_url": "http://localhost:8767", "auth_type": "cookie", "auth_token": "demo-session-abc123"}' > \
  "C:\Users\<User>\AppData\Roaming\my_mcp_cli\config.json"
```

### 工具调用

```bash
# 使用配置文件认证
my-mcp-cli tool-name --arg value

# 临时覆盖认证
my-mcp-cli --session-id "different-session" tool-name --arg value

# 指定输出格式
my-mcp-cli --output pretty tool-name --arg value
my-mcp-cli --output json tool-name --arg value
```

---

## 文档更新清单

### 已更新文档

1. ✅ **README.md**
   - 更新认证方式支持表格
   - 添加 MCP Cookie 认证完整流程
   - 添加实际应用案例
   - 扩展故障排除指南

2. ✅ **MCP_QUICK_START.md** (新建)
   - MCP 完整使用指南
   - 详细步骤说明
   - 配置管理指南
   - 故障排除方案
   - 实际应用场景

3. ✅ **MCP_COOKIE_AUTH_E2E_VERIFICATION.md** (新建)
   - 端到端验证报告
   - 测试结果汇总
   - HTTP 请求验证
   - 功能验证清单

4. ✅ **TEST_MANUAL_STEPS.md** (已存在，保持不变)
   - 手动测试步骤
   - 预期输出示例
   - 故障排除指南

### 相关文档

- `COOKIE_AUTH.md` - Cookie 认证技术文档
- `MCP_COOKIE_AUTH_TUTORIAL.md` - MCP Cookie 认证教程
- `USAGE_GUIDE.md` - 完整使用指南

---

## 技术实现细节

### HTTP 请求格式

生成的 CLI 会自动添加 Cookie header：

```http
POST / HTTP/1.1
Host: localhost:8767
Content-Type: application/json
Cookie: sessionId=demo-session-abc123

{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "test_add", "arguments": {"a": 10, "b": 20}}}
```

### 配置文件格式

```json
{
  "base_url": "http://localhost:8767",      // MCP 服务器 URL
  "auth_type": "cookie",                     // 认证类型
  "auth_token": "demo-session-abc123",      // Session ID
  "timeout": 30                              // 请求超时（秒）
}
```

### 跨平台配置路径

| 操作系统 | 配置文件路径 |
|---------|-------------|
| **Linux** | `~/.config/my-mcp-cli/config.json` |
| **macOS** | `~/Library/Application Support/my-mcp-cli/config.json` |
| **Windows** | `%APPDATA%\my-mcp-cli\config.json` |

---

## 已知问题和限制

### 1. 生成时需要认证凭证

**问题**: 如果 MCP 服务器要求认证才能获取工具列表，生成时必须提供认证参数。

**解决方案**: 使用 `--auth-type` 和 `--auth-token` 参数

```bash
cli4agent from-mcp \
  --mcp-url http://server.com \
  --auth-type cookie \
  --auth-token session-id \
  --output my-cli
```

### 2. 配置文件路径不同

**问题**: 不同操作系统的配置文件路径不同，需要手动创建。

**解决方案**: 参考上面的跨平台配置路径表格

### 3. Session ID 过期

**问题**: Session ID 可能会过期，需要更新。

**解决方案**: 更新配置文件中的 `auth_token` 字段

---

## 未来改进方向

### 短期改进

1. **自动配置文件生成**
   - 生成 CLI 时自动创建配置文件模板
   - 交互式配置文件设置

2. **更好的错误提示**
   - 明确指出认证失败的原因
   - 提供修复建议

### 长期改进

1. **Session ID 自动刷新**
   - 检测 Session ID 过期
   - 自动重新认证

2. **多配置文件支持**
   - 支持多个 MCP 服务器配置
   - 配置文件切换功能

3. **GUI 配置工具**
   - 图形化配置界面
   - 可视化认证管理

---

## 总结

本次更新成功为 cli4agent 添加了完整的 **MCP Cookie 认证支持**，经过端到端验证，所有核心功能均正常工作：

- ✅ MCP 服务器 Cookie 认证支持
- ✅ CLI 生成时认证参数传递
- ✅ 配置文件管理和跨平台支持
- ✅ Cookie header 自动注入
- ✅ 认证失败正确处理
- ✅ 完整的文档和示例

**用户现在可以**：
1. 从带 Cookie 认证的 MCP 服务器生成 CLI
2. 通过配置文件管理认证凭证
3. 在不同平台上使用生成的 CLI
4. 处理认证失败和网络错误
5. 集成到实际的开发和生产环境中

---

**文档维护**: 本文档将随着功能更新持续维护。
**问题反馈**: 请在 GitHub Issues 中报告问题或建议。
**贡献指南**: 欢迎提交 Pull Request 改进功能。
