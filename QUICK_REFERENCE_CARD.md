# cli4agent 快速参考卡

## 🚀 快速开始

### 生成 CLI（HTTP MCP）
```bash
cli4agent from-mcp \
  --mcp-url http://localhost:9876 \
  --auth-type cookie \
  --auth-token session-id-123 \
  --output my-cli
```

### 生成 CLI（SSE MCP - GitMCP.io）
```bash
cli4agent from-mcp \
  --mcp-url "https://gitmcp.io/sse/anthropics/claude-code" \
  --output claude-code-cli
```

### 安装和使用
```bash
cd my-cli
pip install -e .
my-cli tool-name --arg value
```

---

## 🔐 认证方式

### Cookie 认证
```bash
# 生成时指定
cli4agent from-mcp --mcp-url <URL> --auth-type cookie --auth-token <SESSION_ID> --output my-cli

# 运行时指定
my-cli --auth-token "session-id" tool-name --arg value

# 配置文件
cat > ~/.config/my-cli/config.json << 'EOF'
{
  "base_url": "http://mcp-server.com",
  "auth_type": "cookie",
  "auth_token": "session-id-123"
}
EOF
```

### Bearer 认证
```bash
cli4agent from-mcp --mcp-url <URL> --auth-type bearer --auth-token <TOKEN> --output my-cli
```

---

## 📁 配置文件路径

| 系统 | 路径 |
|------|------|
| **Windows** | `%APPDATA%\<cli-name>\config.json` |
| **Linux** | `~/.config/<cli-name>/config.json` |
| **macOS** | `~/Library/Application Support/<cli-name>/config.json` |

**注意**: 配置文件夹名与项目文件夹名一致（例如 `test-cli-new`）

---

## 🎯 优先级规则

认证参数优先级（从高到低）：

1. **命令行参数** - `--auth-token`
2. **环境变量** - `MCP_AUTH_TOKEN`
3. **配置文件** - `auth_token`

---

## 📚 常用命令

### 查看帮助
```bash
my-cli --help
my-cli tool-name --help
```

### 输出格式
```bash
my-cli --output json tool-name --arg value    # JSON 格式
my-cli --output pretty tool-name --arg value  # 美化格式
```

### GitHub 文档查询（GitMCP.io）
```bash
# Python 文档
cli4agent from-mcp --mcp-url "https://gitmcp.io/sse/python/cpython" --output python-docs
python-docs search-python-documentation --query "asyncio"

# React 文档
cli4agent from-mcp --mcp-url "https://gitmcp.io/sse/facebook/react" --output react-docs
react-docs search-facebook-documentation --query "component"
```

---

## 🔧 故障排除

### 检查配置
```bash
# 查看配置文件
cat ~/.config/my-cli/config.json        # Linux/macOS
type %APPDATA%\my-cli\config.json     # Windows
```

### 测试连接
```bash
# 测试 MCP 服务器
curl -X POST http://localhost:9876 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'
```

### 调试模式
```bash
# 使用 JSON 输出查看详细信息
my-cli --output json tool-name --arg value
```

---

## ✅ 已验证的 MCP 服务器

| 服务器 | URL | 认证 | 状态 |
|--------|-----|------|------|
| **本地测试服务器** | `http://localhost:9876` | Cookie | ✅ |
| **GitMCP.io** | `https://gitmcp.io/sse/<owner>/<repo>` | 无 | ✅ |

---

## 🎉 特性总结

- ✅ HTTP 和 SSE 两种传输协议
- ✅ Cookie、Bearer、自定义头认证
- ✅ 命令行、环境变量、配置文件
- ✅ 跨平台支持（Windows、Linux、macOS）
- ✅ 生产就绪，性能稳定

**cli4agent - 让 MCP 服务器变成好用的 CLI 工具！**