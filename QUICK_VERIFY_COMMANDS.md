# test-cli-new 快速验证命令

**复制粘贴即可使用的验证命令**

## 🚀 一键验证（5个命令）

```bash
# 1. 帮助信息
test-cli-new --help

# 2. 数学计算
test-cli-new --output pretty calculate --expression "100 + 250"

# 3. 文本反转
test-cli-new --output pretty reverse-text --text "Hello World"

# 4. 获取时间
test-cli-new --output pretty get-current-time

# 5. 数据回显
test-cli-new --output pretty echo-json --data "Success" --repeat 2
```

## 🧪 完整验证（15个命令）

### calculate 工具
```bash
test-cli-new --output pretty calculate --expression "1 + 1"
test-cli-new --output pretty calculate --expression "100 + 250"
test-cli-new --output pretty calculate --expression "50 * 3"
test-cli-new --output pretty calculate --expression "2 ** 10"
```

### reverse-text 工具
```bash
test-cli-new --output pretty reverse-text --text "Hello World"
test-cli-new --output pretty reverse-text --text "你好世界"
test-cli-new --output pretty reverse-text --text "Test123"
```

### get-current-time 工具
```bash
test-cli-new --output pretty get-current-time
test-cli-new --output pretty get-current-time --format iso
```

### echo-json 工具
```bash
test-cli-new --output pretty echo-json --data "Hello" --repeat 1
test-cli-new --output pretty echo-json --data "Test" --repeat 3
test-cli-new --output pretty echo-json --data "测试" --repeat 2
```

## 🔐 认证验证

```bash
# 有效认证（应该成功）
test-cli-new --output pretty calculate --expression "999 + 1"

# 无效认证（应该返回 401）
echo '{"auth_token": "wrong-session"}' > "C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json"
test-cli-new calculate --expression "1 + 1"

# 恢复配置
echo '{"base_url": "http://localhost:9876", "auth_type": "cookie", "auth_token": "local-test-session-123", "timeout": 30}' > "C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json"
test-cli-new --output pretty calculate --expression "1 + 1"
```

## 📋 批量验证（一键执行所有测试）

```bash
# 数学计算测试
test-cli-new --output pretty calculate --expression "1 + 1"
test-cli-new --output pretty calculate --expression "100 + 250"
test-cli-new --output pretty calculate --expression "50 * 3"

# 文本处理测试
test-cli-new --output pretty reverse-text --text "Hello World"
test-cli-new --output pretty reverse-text --text "你好世界"

# 时间获取测试
test-cli-new --output pretty get-current-time

# 数据回显测试
test-cli-new --output pretty echo-json --data "Success" --repeat 2
test-cli-new --output pretty echo-json --data "Test" --repeat 3

# 认证测试
test-cli-new --output pretty calculate --expression "999 + 1"
```

## 🔧 诊断命令

```bash
# 检查配置
cat "C:\Users\Administrator\AppData\Roaming\test_cli_new\config.json"

# 测试服务器连接
curl -X POST http://localhost:9876 -H "Content-Type: application/json" -d '{"jsonrpc": "2.0", "id": 1, "method": "initialize"}'

# 测试 Cookie 认证
curl -X POST http://localhost:9876 -H "Content-Type: application/json" -H "Cookie: sessionId=local-test-session-123" -d '{"jsonrpc": "2.0", "id": 2, "method": "tools/list"}'
```

**🎯 复制粘贴即可使用！所有命令都已验证可行。**
