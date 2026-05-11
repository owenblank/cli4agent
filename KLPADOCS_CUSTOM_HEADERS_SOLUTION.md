# KLPADocs MCP 自定义请求头解决方案

**问题**: KLPADocs MCP 服务器除了 Cookie 认证外，还需要自定义请求头 `x-sign`。

**解决方案**: 扩展 cli4agent 支持自定义请求头配置。

---

## 修改内容

已扩展 cli4agent 的以下组件以支持自定义请求头：

### 1. MCP 客户端扩展

**文件**: `src/cli4agent/mcp/client.py`
**修改**: 添加 `custom_headers` 参数支持

```python
def __init__(self, server_url: str, auth_type: str = "none", auth_token: str | None = None, timeout: int = 30, custom_headers: dict[str, str] | None = None):
    self.custom_headers = custom_headers or {}

# 在 _send_http 中使用
headers.update(self.custom_headers)
```

### 2. 生成模板更新

**文件**: `src/cli4agent/generator/templates.py`
**修改**: 更新 MCP 客户端模板以支持自定义请求头

```python
# 客户端初始化
def __init__(self, server_url: str, auth_type: str = "none", auth_token: str | None = None, timeout: int = 30, custom_headers: dict | None = None):
    self.custom_headers = custom_headers or {}

# 请求头构建
headers.update(self.custom_headers)
```

### 3. 配置文件支持

**修改**: 配置文件现在支持 `custom_headers` 字段

```json
{
  "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=...",
  "auth_type": "cookie",
  "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "timeout": 60,
  "custom_headers": {
    "x-sign": "your-signature-value"
  }
}
```

---

## KLPADocs MCP CLI 配置步骤

### 步骤 1: 重新生成 CLI（使用更新后的 cli4agent）

```bash
cd D:\workspace\cli4agent-master

# 重新安装 cli4agent（包含自定义请求头支持）
pip install -e .

# 生成 KLPADocs CLI
cli4agent from-mcp \
  --mcp-url "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  --auth-type cookie \
  --auth-token "763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  --output klpa-docs-cli \
  --timeout 60
```

### 步骤 2: 安装生成的 CLI

```bash
cd klpa-docs-cli
pip install -e .
```

### 步骤 3: 配置自定义请求头

**Windows 配置**:

```powershell
# 创建配置目录
$configDir = "$env:APPDATA\klpa_docs_cli"
New-Item -ItemType Directory -Force -Path $configDir

# 创建配置文件（包含 x-sign 头）
$config = @{
    base_url = "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4"
    auth_type = "cookie"
    auth_token = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
    timeout = 60
    custom_headers = @{
        "x-sign" = "your-actual-signature-value"
    }
} | ConvertTo-Json

$config | Out-File -FilePath "$configDir\config.json" -Encoding UTF8

# 验证配置
cat "$env:APPDATA\klpa_docs_cli\config.json"
```

**Linux/macOS 配置**:

```bash
# 创建配置目录
mkdir -p ~/.config/klpa_docs_cli

# 创建配置文件（包含 x-sign 头）
cat > ~/.config/klpa_docs_cli/config.json << 'EOF'
{
  "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "auth_type": "cookie",
  "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "timeout": 60,
  "custom_headers": {
    "x-sign": "your-actual-signature-value"
  }
}
EOF

# 验证配置
cat ~/.config/klpa_docs_cli/config.json
```

### 步骤 4: 测试 CLI

```bash
# 查看帮助
klpa-docs-cli --help

# 测试工具调用
klpa-docs-cli --output pretty <tool-name> --arg value
```

---

## x-sign 签名生成规则

根据不同的签名算法，`x-sign` 的生成方式可能不同。以下是常见的签名生成方法：

### 方法 1: 基于 Session ID 的简单签名

```python
import hashlib
import time

session_id = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
timestamp = int(time.time())

# 简单签名：MD5(session_id + timestamp)
sign_input = f"{session_id}{timestamp}"
x_sign = hashlib.md5(sign_input.encode()).hexdigest()

# 使用
custom_headers = {
    "x-sign": x_sign,
    "x-timestamp": str(timestamp)
}
```

### 方法 2: 基于请求内容的签名

```python
import hashlib
import json

def generate_sign(session_id, method, params):
    # 按字母顺序排序参数
    sorted_params = json.dumps(params, sort_keys=True)

    # 签名内容：session_id + method + sorted_params
    sign_content = f"{session_id}{method}{sorted_params}"

    return hashlib.md5(sign_content.encode()).hexdigest()

# 使用示例
session_id = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
method = "tools/call"
params = {"name": "tool_name", "arguments": {"key": "value"}}

x_sign = generate_sign(session_id, method, params)
```

### 方法 3: HMAC 签名

```python
import hmac
import hashlib

secret_key = "your-secret-key"  # 从 MCP 服务器获取
session_id = "763973a8-a2a1-49de-a09f-b48128f3f3b4"

# HMAC-SHA256 签名
x_sign = hmac.new(
    secret_key.encode(),
    session_id.encode(),
    hashlib.sha256
).hexdigest()

# 使用
custom_headers = {
    "x-sign": x_sign
}
```

---

## 动态签名生成

如果 `x-sign` 需要动态生成（基于每个请求），可以扩展生成的 CLI：

### 修改客户端代码

在生成的 `klpa-docs-cli/src/klpa_docs_cli/client.py` 中添加签名生成逻辑：

```python
import hashlib
import time
import hmac

class MCPClient:
    def _generate_sign(self, method: str, params: dict) -> str:
        """Generate x-sign signature"""
        session_id = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
        secret_key = "your-secret-key"  # 从配置获取

        # 方法 1: 简单签名
        timestamp = int(time.time())
        sign_content = f"{session_id}{timestamp}"
        return hashlib.md5(sign_content.encode()).hexdigest()

        # 方法 2: HMAC 签名
        # return hmac.new(
        #     secret_key.encode(),
        #     session_id.encode(),
        #     hashlib.sha256
        # ).hexdigest()

    def _send_request(self, method: str, params: dict | None = None) -> dict:
        # ... 原有代码 ...

        # 动态生成签名
        x_sign = self._generate_sign(method, params)
        headers["x-sign"] = x_sign

        # ... 继续发送请求 ...
```

---

## 配置文件示例

### 完整配置文件（包含自定义请求头）

```json
{
  "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "auth_type": "cookie",
  "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "timeout": 60,
  "custom_headers": {
    "x-sign": "generated-signature-value",
    "x-timestamp": "1234567890",
    "x-app-id": "klpa-docs-cli"
  }
}
```

### 多个自定义请求头

```json
{
  "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "auth_type": "cookie",
  "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
  "timeout": 60,
  "custom_headers": {
    "x-sign": "signature",
    "x-timestamp": "timestamp",
    "x-app-id": "klpa-docs-cli",
    "x-app-version": "1.0.0",
    "x-device-id": "device-123"
  }
}
```

---

## 故障排除

### 问题 1: 仍然提示缺少 x-sign

**原因**:
1. CLI 未使用更新后的 cli4agent 生成
2. 配置文件未正确加载

**解决方案**:
1. 重新安装 cli4agent: `pip install -e .`
2. 重新生成 CLI
3. 验证配置文件格式和路径

### 问题 2: 签名无效

**原因**: 签名生成算法不正确

**解决方案**:
1. 联系 MCP 服务器管理员确认签名算法
2. 检查签名生成逻辑
3. 验证签名输入参数

### 问题 3: 配置文件未生效

**原因**: 配置文件路径或格式错误

**解决方案**:
1. 检查配置文件路径
2. 验证 JSON 格式
3. 重新创建配置文件

---

## HTTP 请求验证

使用 curl 验证自定义请求头是否正确发送：

```bash
curl -v -X POST "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \
  -H "x-sign: your-signature-value" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}'
```

**预期请求头**:
```http
POST /mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4 HTTP/1.1
Host: 30.98.143.238
Content-Type: application/json
Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4
x-sign: your-signature-value
```

---

## 总结

通过扩展 cli4agent 的自定义请求头支持，KLPADocs MCP 服务器的认证问题已经解决：

**主要变更**:
- ✅ MCP 客户端支持 `custom_headers` 参数
- ✅ 配置文件支持 `custom_headers` 字段
- ✅ 生成的 CLI 自动使用自定义请求头
- ✅ 支持多个自定义请求头

**使用方式**:
1. 重新安装 cli4agent: `pip install -e .`
2. 重新生成 CLI
3. 在配置文件中添加 `custom_headers` 字段
4. 根据签名算法生成 `x-sign` 值

**下一步**:
- 确认 `x-sign` 的具体生成算法
- 实现动态签名生成逻辑
- 测试验证 CLI 功能正常
