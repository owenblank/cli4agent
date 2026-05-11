# DashScope API 快速参考卡片

## 🚀 快速开始

```bash
# 1. 生成 CLI
cli4agent from-openapi --openapi dashscope.yaml --output dashscope-cli

# 2. 安装
cd dashscope-cli && uv pip install -e .

# 3. 调用 API
dashscope-cli create-chat-completion \
  --auth-token "sk-your-api-key" \
  --raw-data '{"model": "qwen-max", "messages": [{"role": "user", "content": "你好"}]}'
```

## 📋 认证方式

### 命令行参数（推荐用于开发）

```bash
dashscope-cli create-chat-completion \
  --auth-token "sk-your-api-key" \
  --raw-data '{...}'
```

### 配置文件（推荐用于生产）

```bash
# 创建配置文件
mkdir -p ~/.config/dashscope-cli
cat > ~/.config/dashscope-cli/config.json << EOF
{
  "auth_type": "bearer",
  "auth_token": "sk-your-api-key"
}
EOF

# 直接调用（无需参数）
dashscope-cli create-chat-completion --raw-data '{...}'
```

## 🎯 常用命令

### 简单对话

```bash
dashscope-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "什么是人工智能？"}
    ]
  }' \
  -o pretty
```

### 多轮对话

```bash
dashscope-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "我叫张三"},
      {"role": "assistant", "content": "你好张三！"},
      {"role": "user", "content": "我叫什么名字？"}
    ]
  }'
```

### 使用 JSON 文件

```bash
# 创建请求文件
cat > request.json << EOF
{
  "model": "qwen-max",
  "messages": [
    {"role": "user", "content": "写一个快速排序算法"}
  ]
}
EOF

# 调用
dashscope-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data request.json
```

## 🔧 配置文件位置

| 系统 | 配置文件路径 |
|------|-------------|
| Linux | `~/.config/dashscope-cli/config.json` |
| macOS | `~/Library/Application Support/dashscope-cli/config.json` |
| Windows | `%APPDATA%\dashscope-cli\config.json` |

## ⚙️ 配置文件格式

```json
{
  "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
  "auth_type": "bearer",
  "auth_token": "sk-your-api-key",
  "timeout": 30
}
```

## 🛠️ 故障排除

### 401 Unauthorized

```bash
# 检查 API Key
# 1. 确认 API Key 未过期
# 2. 确认 API Key 有权限
# 3. 重新生成 API Key
```

### 编码问题

```bash
# 如果遇到编码错误，转换文件编码
iconv -f GBK -t UTF-8 dashscope.yaml > dashscope-utf8.yaml
cli4agent from-openapi --openapi dashscope-utf8.yaml --output dashscope-cli
```

### SSL 证书问题

```bash
# 临时禁用 SSL 验证（仅用于测试）
CLI4AGENT_SSL_VERIFY=false dashscope-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data '{...}'
```

## 📚 更多资源

- [详细使用指南](DASHSCOPE_AUTH_EXAMPLE.md)
- [验证报告](DASHSCOPE_VERIFICATION_REPORT.md)
- [DashScope 官方文档](https://help.aliyun.com/zh/dashscope/)

---

**提示**: 使用 `--help` 参数查看完整的命令选项：
```bash
dashscope-cli --help
dashscope-cli create-chat-completion --help
```
