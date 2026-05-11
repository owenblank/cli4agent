# MCP Cookie 认证快速开始

这个目录包含了完整的 MCP Cookie 认证示例，可以直接运行和学习。

## 📁 文件说明

### 核心文件

- **MCP_COOKIE_AUTH_TUTORIAL.md** - 完整的教程文档
- **mcp_server_demo.py** - MCP 服务器（支持 Cookie 认证）
- **mcp_cli_demo.sh** - Shell 脚本演示
- **mcp_cli_integration.py** - Python 集成示例

### 文档文件

- **README.md** - 项目主文档
- **USAGE_GUIDE.md** - 详细使用指南
- **COOKIE_AUTH.md** - Cookie 认证说明
- **MCP_COOKIE_AUTH_VERIFICATION.md** - 验证报告

## 🚀 快速开始

### 步骤 1: 启动 MCP 服务器

```bash
# 在终端 1 中运行
python mcp_server_demo.py
```

你会看到：

```
============================================================
🚀 MCP Cookie 认证演示服务器
============================================================
📍 服务地址: http://localhost:8766
🔑 有效会话ID: demo-session-abc123

📋 可用工具:
   - get_weather:  查询天气
   - calculate:    数学计算
   - get_time:     获取时间
   - echo:         回显文本
   - greet:        问候语

✅ 服务器启动中...
```

### 步骤 2: 生成 CLI 工具

```bash
# 在终端 2 中运行
cli4agent from-mcp --mcp-url http://localhost:8766 --output demo-mcp-cli
```

输出：

```
Parsing OpenAPI spec: http://localhost:8766
Found 5 operations
Generating CLI to: demo-mcp-cli
[OK] Generated CLI: demo-mcp-cli
```

### 步骤 3: 安装 CLI

```bash
cd demo-mcp-cli
pip install -e .
```

### 步骤 4: 配置 Cookie 认证

```bash
# 创建配置文件
mkdir -p ~/.config/demo-mcp-cli

cat > ~/.config/demo-mcp-cli/config.json << 'EOF'
{
  "base_url": "http://localhost:8766",
  "auth_type": "cookie",
  "auth_token": "demo-session-abc123",
  "timeout": 30
}
EOF
```

### 步骤 5: 使用 CLI

```bash
# 查看帮助
demo-mcp-cli --help

# 查询天气
demo-mcp-cli --output pretty get-weather --city "北京"

# 数学计算
demo-mcp-cli --output pretty calculate --expression "2 + 2"

# 获取时间
demo-mcp-cli --output pretty get-time --timezone "Asia/Shanghai"

# 问候语
demo-mcp-cli --output pretty greet --name "张三" --language "zh"
```

## 📝 详细教程

查看 **MCP_COOKIE_AUTH_TUTORIAL.md** 获取：
- 完整的环境准备步骤
- MCP 服务器创建详解
- CLI 生成过程说明
- Cookie 认证配置方法
- 使用示例和最佳实践
- 常见问题解决方案

## 🎯 运行演示脚本

### Shell 脚本演示

```bash
# 确保已安装 CLI
cd demo-mcp-cli && pip install -e . && cd ..

# 运行演示脚本
chmod +x mcp_cli_demo.sh
./mcp_cli_demo.sh
```

### Python 集成示例

```bash
# 运行 Python 集成示例
python mcp_cli_integration.py
```

## 🔧 故障排除

### 问题 1: CLI 未安装

```bash
# 错误
demo-mcp-cli: command not found

# 解决
cd demo-mcp-cli
pip install -e .
```

### 问题 2: 认证失败

```bash
# 错误
Unauthorized

# 解决
# 检查配置文件
cat ~/.config/demo-mcp-cli/config.json

# 检查服务器日志（在终端 1）
# 确认使用正确的 session-id
```

### 问题 3: 服务器未运行

```bash
# 错误
Connection refused

# 解决
# 在终端 1 启动服务器
python mcp_server_demo.py
```

## 📚 相关文档

- [主 README](README.md) - 项目总览
- [使用指南](USAGE_GUIDE.md) - 详细使用说明
- [Cookie 认证](COOKIE_AUTH.md) - Cookie 认证详解
- [验证报告](MCP_COOKIE_AUTH_VERIFICATION.md) - 功能验证

## 💡 提示

1. **服务器必须先运行**：确保 `python mcp_server_demo.py` 正在运行
2. **配置 Cookie 认证**：在配置文件中设置 `auth_type: "cookie"`
3. **使用正确的 session-id**：使用 `demo-session-abc123`
4. **查看日志**：服务器终端会显示所有请求日志

## 🎉 开始使用

现在你已经准备好使用 MCP Cookie 认证了！

1. 阅读 [MCP_COOKIE_AUTH_TUTORIAL.md](MCP_COOKIE_AUTH_TUTORIAL.md)
2. 运行示例脚本
3. 集成到你自己的项目中
4. 享受 MCP + Cookie 认证的便利！

---

**祝使用愉快！** 🚀
