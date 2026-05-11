# DashScope API 认证调用示例

## API 信息

- **服务提供商**: 阿里云 DashScope (通义千问)
- **API 类型**: Bearer Token 认证
- **Base URL**: `https://dashscope.aliyuncs.com/compatible-mode/v1`
- **认证方式**: HTTP Bearer Token

## 获取 API Key

1. 访问 [阿里云 DashScope 控制台](https://dashscope.console.aliyun.com/)
2. 创建 API Key
3. 保存 API Key（格式类似：`sk-xxxxxxxxxxxxxxxxxxxxx`）

## 方法 1: 使用命令行参数（推荐用于测试）

```bash
# 进入生成的 CLI 目录
cd /tmp/dashscope-cli
uv pip install -e .

# 调用聊天 API（使用命令行参数）
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-your-api-key-here" \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "你好，请介绍一下自己"}
    ]
  }'
```

## 方法 2: 使用配置文件（推荐用于生产环境）

### 步骤 1: 创建配置文件

```bash
# Windows 配置文件位置
mkdir -p "$env:APPDATA\petstore_ai_chat_api_cli"
cat > "$env:APPDATA\petstore_ai_chat_api_cli\config.json" << EOF
{
  "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
  "auth_type": "bearer",
  "auth_token": "sk-your-api-key-here",
  "timeout": 30
}
EOF

# Linux/macOS 配置文件位置
mkdir -p ~/.config/petstore_ai_chat_api_cli
cat > ~/.config/petstore_ai_chat_api_cli/config.json << EOF
{
  "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
  "auth_type": "bearer",
  "auth_token": "sk-your-api-key-here",
  "timeout": 30
}
EOF
```

### 步骤 2: 调用 API（无需传递 token）

```bash
# 配置文件已包含认证信息，直接调用
petstore_ai_chat_api-cli create-chat-completion \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "你好，请介绍一下自己"}
    ]
  }'
```

## 方法 3: 使用环境变量（推荐用于脚本）

```bash
# 设置环境变量
export DASHSCOPE_API_KEY="sk-your-api-key-here"

# 在脚本中使用
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "$DASHSCOPE_API_KEY" \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "你好"}
    ]
  }'
```

## 完整调用示例

### 示例 1: 简单对话

```bash
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "什么是人工智能？"}
    ]
  }' \
  -o pretty
```

### 示例 2: 多轮对话

```bash
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "我叫张三"},
      {"role": "assistant", "content": "你好张三，很高兴认识你！"},
      {"role": "user", "content": "我叫什么名字？"}
    ]
  }' \
  -o pretty
```

### 示例 3: 流式输出（如果支持）

```bash
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "写一首诗"}
    ],
    "stream": true
  }'
```

### 示例 4: 使用 JSON 文件

```bash
# 创建请求文件
cat > request.json << EOF
{
  "model": "qwen-max",
  "messages": [
    {"role": "system", "content": "你是一个专业的代码助手"},
    {"role": "user", "content": "用 Python 写一个快速排序"}
  ]
}
EOF

# 使用文件路径
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data request.json \
  -o pretty
```

## 认证验证

### 验证认证头是否正确发送

```bash
# 启用详细日志（如果 CLI 支持）
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-xxxxx" \
  --raw-data '{"model": "qwen-max", "messages": [{"role": "user", "content": "测试"}]}'
```

### 使用 curl 验证（对比测试）

```bash
# 使用 curl 测试相同的请求
curl -X POST "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer sk-xxxxx" \
  -d '{
    "model": "qwen-max",
    "messages": [
      {"role": "user", "content": "测试"}
    ]
  }'
```

## 故障排除

### 问题 1: 401 Unauthorized

```bash
# 检查 API Key 是否正确
# 1. 确认 API Key 没有过期
# 2. 确认 API Key 有足够的权限
# 3. 确认 API Key 格式正确（以 sk- 开头）

# 重新生成 API Key 后更新配置
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-new-api-key" \
  --raw-data '{"model": "qwen-max", "messages": [{"role": "user", "content": "测试"}]}'
```

### 问题 2: 配置文件位置

```bash
# 查看配置文件位置
python -c "
import sys
from pathlib import Path
import os

if sys.platform == 'win32':
    config_dir = Path(os.getenv('APPDATA', Path.home() / 'AppData' / 'Roaming'))
elif sys.platform == 'darwin':
    config_dir = Path.home() / 'Library' / 'Application Support'
else:
    config_dir = Path(os.getenv('XDG_CONFIG_HOME', Path.home() / '.config'))

print(config_dir / 'petstore_ai_chat_api_cli' / 'config.json')
"

# 手动检查配置文件
cat ~/.config/petstore_ai_chat_api_cli/config.json  # Linux/macOS
cat $env:APPDATA\petstore_ai_chat_api_cli\config.json  # Windows
```

### 问题 3: 认证参数未生效

```bash
# 确认使用了正确的参数名
# --auth-token 用于 Bearer 和 Basic 认证
# --api-key 用于 API Key 认证

# DashScope 使用 Bearer 认证
petstore_ai_chat_api-cli create-chat-completion \
  --auth-token "sk-xxxxx" \  # 正确
  --raw-data '{"model": "qwen-max", "messages": [{"role": "user", "content": "测试"}]}'
```

## 安全建议

1. **不要在命令行历史中暴露 API Key**
   ```bash
   # ❌ 不好：API Key 会出现在 bash 历史
   petstore_ai_chat_api-cli create-chat-completion --auth-token "sk-secret"

   # ✅ 好：使用配置文件或环境变量
   export API_KEY="sk-secret"
   petstore_ai_chat_api-cli create-chat-completion --auth-token "$API_KEY"
   ```

2. **设置配置文件权限**
   ```bash
   # Linux/macOS: 只有你能读取
   chmod 600 ~/.config/petstore_ai_chat_api_cli/config.json

   # Windows: 使用文件属性设置权限
   ```

3. **使用不同的 API Key**
   ```bash
   # 开发环境
   echo '{"auth_token": "sk-dev-key"}' > ~/.config/petstore_ai_chat_api_cli/config.json

   # 生产环境
   echo '{"auth_token": "sk-prod-key"}' > ~/.config/petstore_ai_chat_api_cli/config.json
   ```

## 生成的代码说明

cli4agent 自动生成了以下认证相关代码：

1. **配置文件 (config.py)**
   ```python
   DEFAULT_CONFIG = {
       "auth_type": "bearer",  # 自动从 OpenAPI spec 识别
       "auth_token": None,
   }
   ```

2. **HTTP 客户端 (http_client.py)**
   ```python
   def _get_headers(self):
       if self.auth_type == "bearer" and self.auth_token:
           headers["Authorization"] = f"Bearer {self.auth_token}"
   ```

3. **CLI 参数 (cli.py)**
   ```python
   parser.add_argument("--auth-token", help="Authentication token")

   # 命令行参数覆盖配置文件
   auth_token = config.get("auth_token")
   if hasattr(args, "auth_token") and args.auth_token is not None:
       auth_token = args.auth_token
   ```

## 总结

通过 cli4agent 生成的 CLI 完美支持 DashScope API 的 Bearer Token 认证：

- ✅ 自动识别 OpenAPI spec 中的认证类型
- ✅ 支持命令行参数和配置文件两种方式
- ✅ 命令行参数优先级高于配置文件
- ✅ 完整的错误处理和友好的错误提示

---

**测试日期**: 2025-04-27
**cli4agent 版本**: 0.1.0
**DashScope API 版本**: OpenAI 兼容模式
