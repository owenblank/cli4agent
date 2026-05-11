# test-cli-new 完整验证命令清单

**CLI 名称**: test-cli-new
**MCP 服务器**: http://localhost:9876
**Session ID**: local-test-session-123
**配置路径**: `C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json`

---

## 📋 完整验证命令清单

### 1. 基础功能验证

```bash
# 查看帮助信息
test-cli-new --help

# 查看可用命令
test-cli-new calculate --help
test-cli-new reverse-text --help
test-cli-new get-current-time --help
test-cli-new echo-json --help
```

### 2. calculate 工具验证

#### 基础计算
```bash
test-cli-new --output pretty calculate --expression "1 + 1"
test-cli-new --output pretty calculate --expression "2 + 3"
test-cli-new --output pretty calculate --expression "10 - 5"
test-cli-new --output pretty calculate --expression "5 * 5"
test-cli-new --output pretty calculate --expression "100 / 25"
```

#### 高级运算
```bash
test-cli-new --output pretty calculate --expression "2 ** 8"
test-cli-new --output pretty calculate --expression "10 ** 2"
test-cli-new --output pretty calculate --expression "100 + 250"
test-cli-new --output pretty calculate --expression "50 * 3"
test-cli-new --output pretty calculate --expression "(10 + 5) * 2"
```

#### 边界测试
```bash
test-cli-new --output pretty calculate --expression "0 + 0"
test-cli-new --output pretty calculate --expression "-10 + 20"
test-cli-new --output pretty calculate --expression "-5 * -3"
test-cli-new --output pretty calculate --expression "999999 + 1"
```

#### JSON 格式输出
```bash
test-cli-new --output json calculate --expression "99 + 1"
test-cli-new --output json calculate --expression "2 ** 10"
```

### 3. reverse-text 工具验证

#### 英文文本
```bash
test-cli-new --output pretty reverse-text --text "Hello World"
test-cli-new --output pretty reverse-text --text "MCP Server"
test-cli-new --output pretty reverse-text --text "Cookie Auth"
```

#### 中文文本
```bash
test-cli-new --output pretty reverse-text --text "你好世界"
test-cli-new --output pretty reverse-text --text "测试文本"
test-cli-new --output pretty reverse-text --text "CLI 工具"
```

#### 数字和符号
```bash
test-cli-new --output pretty reverse-text --text "12345"
test-cli-new --output pretty reverse-text --text "!@#$%^&*"
test-cli-new --output pretty reverse-text --text "Test123中文!@#"
```

#### 边界测试
```bash
test-cli-new --output pretty reverse-text --text ""
test-cli-new --output pretty reverse-text --text "a"
test-cli-new --output pretty reverse-text --text "AB"
```

### 4. get-current-time 工具验证

```bash
# 默认格式
test-cli-new --output pretty get-current-time

# 不同时间格式（注意：格式参数可能有限制）
test-cli-new --output pretty get-current-time --format iso
test-cli-new --output pretty get-current-time --format readable
```

### 5. echo-json 工具验证

#### 基础回显
```bash
test-cli-new --output pretty echo-json --data "Hello"
test-cli-new --output pretty echo-json --data "Test"
test-cli-new --output pretty echo-json --data "12345"
```

#### 重复回显
```bash
test-cli-new --output pretty echo-json --data "Success" --repeat 1
test-cli-new --output pretty echo-json --data "Test" --repeat 3
test-cli-new --output pretty echo-json --data "Repeat" --repeat 5
```

#### 中文内容
```bash
test-cli-new --output pretty echo-json --data "中文测试" --repeat 2
test-cli-new --output pretty echo-json --data "验证成功" --repeat 3
```

#### 边界测试
```bash
test-cli-new --output pretty echo-json --data "Max" --repeat 100
test-cli-new --output pretty echo-json --data "Edge case" --repeat 1
```

### 6. Cookie 认证验证

#### 有效 Session ID 测试
```bash
test-cli-new --output pretty calculate --expression "1 + 1"
test-cli-new --output pretty reverse-text --text "Auth Test"
test-cli-new --output pretty echo-json --data "Authenticated" --repeat 1
```

#### 无效 Session ID 测试（应返回 401）
```bash
# Windows PowerShell
$config = @{
    "base_url" = "http://localhost:9876"
    "auth_type" = "cookie"
    "auth_token" = "wrong-session-id"
    "timeout" = 30
} | ConvertTo-Json

$configDir = "$env:APPDATA\test_cli_new"
New-Item -ItemType Directory -Force -Path $configDir | Out-Null
$config | Out-File -FilePath "$configDir\config.json" -Encoding UTF8

# 测试（应该失败）
test-cli-new calculate --expression "1 + 1"
```

#### 恢复正确配置
```bash
# 恢复正确的 session ID
echo '{"base_url": "http://localhost:9876", "auth_type": "cookie", "auth_token": "local-test-session-123", "timeout": 30}' > "C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json"

# 验证恢复成功
test-cli-new --output pretty calculate --expression "100 + 200"
```

### 7. 输出格式验证

```bash
# JSON 格式（紧凑）
test-cli-new --output json calculate --expression "10 + 20"
test-cli-new --output json reverse-text --text "Format Test"

# Pretty 格式（美化）
test-cli-new --output pretty calculate --expression "10 + 20"
test-cli-new --output pretty reverse-text --text "Format Test"
```

### 8. 性能和压力测试

```bash
# 连续快速调用
test-cli-new --output json calculate --expression "1 + 1"
test-cli-new --output json calculate --expression "2 + 2"
test-cli-new --output json calculate --expression "3 + 3"
test-cli-new --output json calculate --expression "4 + 4"
test-cli-new --output json calculate --expression "5 + 5"

# 大数据量测试
test-cli-new --output pretty echo-json --data "Large data test with many characters to verify performance" --repeat 50
```

### 9. HTTP 通信验证

```bash
# 验证 Cookie header 发送
curl -v -X POST http://localhost:9876 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=local-test-session-123" \
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "calculate", "arguments": {"expression": "5 + 3"}}}'

# 验证 tools/list 请求
curl -X POST http://localhost:9876 \
  -H "Content-Type: application/json" \
  -H "Cookie: sessionId=local-test-session-123" \
  -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}'
```

### 10. 配置文件管理

```bash
# 查看配置文件
cat "C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json"

# 验证配置文件格式
python -c "import json; print(json.dumps(json.load(open(r'C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json')), indent=2))"

# 配置热更新测试
# 1. 修改配置文件中的 timeout 参数
# 2. 立即测试 CLI，应该使用新的 timeout 值
```

---

## 🎯 快速验证命令集

### 基础功能快速验证
```bash
test-cli-new --help
test-cli-new --output pretty calculate --expression "2 + 2"
test-cli-new --output pretty reverse-text --text "Test"
test-cli-new --output pretty get-current-time
test-cli-new --output pretty echo-json --data "OK" --repeat 1
```

### 完整功能验证
```bash
# 数学计算
test-cli-new --output pretty calculate --expression "100 + 250"
test-cli-new --output pretty calculate --expression "2 ** 10"

# 文本处理
test-cli-new --output pretty reverse-text --text "Hello World"
test-cli-new --output pretty reverse-text --text "你好世界"

# 时间获取
test-cli-new --output pretty get-current-time

# 数据回显
test-cli-new --output pretty echo-json --data "Success" --repeat 3
```

### 认证功能验证
```bash
# 有效认证
test-cli-new --output pretty calculate --expression "1 + 1"

# 无效认证（先修改配置）
echo '{"auth_token": "wrong"}' > config_path
test-cli-new calculate --expression "1 + 1"  # 应该返回 401

# 恢复配置
echo '{"auth_token": "local-test-session-123"}' > config_path
test-cli-new --output pretty calculate --expression "1 + 1"  # 应该成功
```

---

## 📊 预期结果汇总

### calculate 工具
- `1 + 1` → `2`
- `100 + 250` → `350`
- `50 * 3` → `150`
- `2 ** 10` → `1024`

### reverse-text 工具
- `"Hello World"` → `"dlroW olleH"`
- `"你好世界"` → `"界世好你"`

### get-current-time 工具
- 默认格式 → `2026-04-29T17:03:37.679654`
- ISO 格式 → `2026-04-29T17:03:37.679654`

### echo-json 工具
- `--data "Success" --repeat 2` → `["Success", "Success"]`
- `--data "Test" --repeat 3` → `["Test", "Test", "Test"]`

---

## 🔧 故障排除命令

### 问题诊断
```bash
# 检查配置文件
cat "C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json"

# 检查 MCP 服务器状态
curl -X POST http://localhost:9876 -H "Content-Type: application/json" -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'

# 测试认证
curl -X POST http://localhost:9876 -H "Content-Type: application/json" -H "Cookie: sessionId=local-test-session-123" -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}'
```

### 配置重置
```bash
# 重置为默认配置
echo '{"base_url": "http://localhost:9876", "auth_type": "cookie", "auth_token": "local-test-session-123", "timeout": 30}' > "C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json"
```

---

**所有验证命令已准备完毕！你可以使用这些命令来完整验证 test-cli-new CLI 的所有功能。** 🎯
