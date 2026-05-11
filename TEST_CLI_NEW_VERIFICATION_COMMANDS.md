#!/bin/bash
# test-cli-new 完整验证命令集合
# 本地 MCP Cookie 认证 CLI 工具验证

echo "=========================================="
echo "  test-cli-new 完整验证命令集合"
echo "=========================================="
echo ""

# ============================================================================
# 基础功能验证
# ============================================================================

echo "【基础功能验证】"
echo ""

echo "1. 查看帮助信息："
echo "test-cli-new --help"
echo ""

echo "2. 查看版本信息（如果有）："
echo "test-cli-new --version"
echo ""

# ============================================================================
# 工具 1: calculate - 数学计算工具
# ============================================================================

echo "【工具 1: calculate - 数学计算工具】"
echo ""

echo "基础计算："
echo "test-cli-new --output pretty calculate --expression \"1 + 1\""
echo ""

echo "复杂数学运算："
echo "test-cli-new --output pretty calculate --expression \"100 + 250\""
echo "test-cli-new --output pretty calculate --expression \"50 * 3\""
echo "test-cli-new --output pretty calculate --expression \"1000 / 25\""
echo "test-cli-new --output pretty calculate --expression \"2 ** 10\""
echo ""

echo "带括号的表达式："
echo "test-cli-new --output pretty calculate --expression \"(10 + 5) * 2\""
echo "test-cli-new --output pretty calculate --expression \"100 - (25 + 15)\""
echo ""

echo "小数计算："
echo "test-cli-new --output pretty calculate --expression \"3.14 * 2\""
echo "test-cli-new --output pretty calculate --expression \"10.5 / 2\""
echo ""

echo "JSON 格式输出："
echo "test-cli-new --output json calculate --expression \"99 + 1\""
echo ""

# ============================================================================
# 工具 2: reverse-text - 文本反转工具
# ============================================================================

echo "【工具 2: reverse-text - 文本反转工具】"
echo ""

echo "英文文本反转："
echo "test-cli-new --output pretty reverse-text --text \"Hello World\""
echo "test-cli-new --output pretty reverse-text --text \"MCP Server\""
echo ""

echo "中文文本反转："
echo "test-cli-new --output pretty reverse-text --text \"你好世界\""
echo "test-cli-new --output pretty reverse-text --text \"测试文本\""
echo ""

echo "数字和符号："
echo "test-cli-new --output pretty reverse-text --text \"12345\""
echo "test-cli-new --output pretty reverse-text --text \"!@#\$%^&*\""
echo ""

echo "混合内容："
echo "test-cli-new --output pretty reverse-text --text \"Test123中文!@#\""
echo ""

echo "空字符串测试："
echo "test-cli-new --output pretty reverse-text --text \"\""
echo ""

# ============================================================================
# 工具 3: get-current-time - 获取当前时间工具
# ============================================================================

echo "【工具 3: get-current-time - 获取当前时间工具】"
echo ""

echo "默认格式（ISO）："
echo "test-cli-new --output pretty get-current-time"
echo ""

echo "可读格式："
echo "test-cli-new --output pretty get-current-time --format readable"
echo ""

echo "时间戳格式："
echo "test-cli-new --output pretty get-current-time --format timestamp"
echo ""

echo "ISO 格式："
echo "test-cli-new --output pretty get-current-time --format iso"
echo ""

echo "不同格式对比测试："
echo "test-cli-new --output json get-current-time --format iso"
echo "test-cli-new --output json get-current-time --format readable"
echo "test-cli-new --output json get-current-time --format timestamp"
echo ""

# ============================================================================
# 工具 4: echo-json - JSON 回显工具
# ============================================================================

echo "【工具 4: echo-json - JSON 回显工具】"
echo ""

echo "基础回显："
echo "test-cli-new --output pretty echo-json --data \"Hello\""
echo ""

echo "重复回显："
echo "test-cli-new --output pretty echo-json --data \"Test\" --repeat 1"
echo "test-cli-new --output pretty echo-json --data \"Test\" --repeat 3"
echo "test-cli-new --output pretty echo-json --data \"Test\" --repeat 5"
echo ""

echo "中文回显："
echo "test-cli-new --output pretty echo-json --data \"中文测试\" --repeat 2"
echo ""

echo "长文本回显："
echo "test-cli-new --output pretty echo-json --data \"Long text with multiple words\" --repeat 2"
echo ""

echo "特殊字符："
echo "test-cli-new --output pretty echo-json --data \"!@#\$%^&*()\" --repeat 1"
echo ""

echo "JSON 格式输出："
echo "test-cli-new --output json echo-json --data \"JSON Test\" --repeat 2"
echo ""

# ============================================================================
# Cookie 认证验证
# ============================================================================

echo "【Cookie 认证验证】"
echo ""

echo "有效 Session ID 测试："
echo "# 确保配置文件包含正确的 session ID"
echo "test-cli-new --output pretty calculate --expression \"1 + 1\""
echo ""

echo "无效 Session ID 测试（应返回 401）："
echo "# 修改配置文件使用错误的 session ID"
echo "echo '{\"base_url\": \"http://localhost:9876\", \"auth_type\": \"cookie\", \"auth_token\": \"wrong-session\", \"timeout\": 30}' > \"C:\\Users\\Administrator\\AppData\\Roaming\\test_cli_new\\config.json\""
echo "test-cli-new calculate --expression \"1 + 1\""
echo ""

echo "恢复正确配置："
echo "# 恢复正确的 session ID"
echo "echo '{\"base_url\": \"http://localhost:9876\", \"auth_type\": \"cookie\", \"auth_token\": \"local-test-session-123\", \"timeout\": 30}' > \"C:\\Users\\Administrator\\AppData\\Roaming\\test_cli_new\\config.json\""
echo "test-cli-new --output pretty calculate --expression \"1 + 1\""
echo ""

# ============================================================================
# 输出格式验证
# ============================================================================

echo "【输出格式验证】"
echo ""

echo "JSON 格式输出："
echo "test-cli-new --output json calculate --expression \"10 + 20\""
echo "test-cli-new --output json reverse-text --text \"Format Test\""
echo ""

echo "Pretty 格式输出："
echo "test-cli-new --output pretty calculate --expression \"10 + 20\""
echo "test-cli-new --output pretty reverse-text --text \"Format Test\""
echo ""

# ============================================================================
# 边界情况测试
# ============================================================================

echo "【边界情况测试】"
echo ""

echo "大数计算："
echo "test-cli-new --output pretty calculate --expression \"999999 + 1\""
echo ""

echo "零值测试："
echo "test-cli-new --output pretty calculate --expression \"0 + 0\""
echo "test-cli-new --output pretty calculate --expression \"100 * 0\""
echo ""

echo "负数计算："
echo "test-cli-new --output pretty calculate --expression \"-10 + 5\""
echo "test-cli-new --output pretty calculate --expression \"-5 * -3\""
echo ""

echo "空文本测试："
echo "test-cli-new --output pretty reverse-text --text \"\""
echo ""

echo "最大重复次数："
echo "test-cli-new --output pretty echo-json --data \"Max\" --repeat 100"
echo ""

# ============================================================================
# 性能测试
# ============================================================================

echo "【性能测试】"
echo ""

echo "连续快速调用测试："
echo "test-cli-new --output json calculate --expression \"1 + 1\""
echo "test-cli-new --output json calculate --expression \"2 + 2\""
echo "test-cli-new --output json calculate --expression \"3 + 3\""
echo "test-cli-new --output json calculate --expression \"4 + 4\""
echo "test-cli-new --output json calculate --expression \"5 + 5\""
echo ""

echo "大数据量处理："
echo "test-cli-new --output pretty echo-json --data \"Large data test with many characters\" --repeat 50"
echo ""

# ============================================================================
# 错误处理测试
# ============================================================================

echo "【错误处理测试】"
echo ""

echo "无效表达式（应该返回错误）："
echo "test-cli-new --output pretty calculate --expression \"invalid ++ expression\""
echo ""

echo "缺少必需参数（应该返回错误）："
echo "test-cli-new --output pretty calculate"
echo "test-cli-new --output pretty reverse-text"
echo "test-cli-new --output pretty echo-json"
echo ""

echo "无效格式参数（应该使用默认或返回错误）："
echo "test-cli-new --output pretty get-current-time --format invalid"
echo ""

# ============================================================================
# 组合功能测试
# ============================================================================

echo "【组合功能测试】"
echo ""

echo "计算 + 时间 + 回显组合："
echo "test-cli-new --output pretty calculate --expression \"100 + 200\""
echo "test-cli-new --output pretty get-current-time --format readable"
echo "test-cli-new --output pretty echo-json --data \"Combined Test\" --repeat 1"
echo ""

echo "文本处理组合："
echo "test-cli-new --output pretty reverse-text --text \"Original Text\""
echo "test-cli-new --output pretty reverse-text --text \"Reversed Text\""
echo "test-cli-new --output pretty echo-json --data \"Text processing test\" --repeat 2"
echo ""

# ============================================================================
# HTTP 通信验证
# ============================================================================

echo "【HTTP 通信验证】"
echo ""

echo "使用 curl 验证 Cookie header 发送："
echo "curl -v -X POST http://localhost:9876 \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -H \"Cookie: sessionId=local-test-session-123\" \\"
echo "  -d '{\"jsonrpc\": \"2.0\", \"id\": 1, \"method\": \"tools/call\", \"params\": {\"name\": \"calculate\", \"arguments\": {\"expression\": \"1 + 1\"}}}'"
echo ""

echo "测试工具列表获取："
echo "curl -X POST http://localhost:9876 \\"
echo "  -H \"Content-Type: application/json\" \\"
echo "  -H \"Cookie: sessionId=local-test-session-123\" \\"
echo "  -d '{\"jsonrpc\": \"2.0\", \"id\": 1, \"method\": \"tools/list\"}'"
echo ""

# ============================================================================
# 配置管理验证
# ============================================================================

echo "【配置管理验证】"
echo ""

echo "查看配置文件位置："
echo "echo %APPDATA%\\test_cli_new\\config.json"
echo ""

echo "查看配置内容："
echo "cat \"C:\\Users\\Administrator\\AppData\\Roaming\\test_cli_new\\config.json\""
echo ""

echo "测试配置热更新（修改配置后无需重启 CLI）："
echo "# 修改 timeout 参数"
echo "# CLI 应该使用新的 timeout 值"
echo ""

# ============================================================================
# 完整功能演示
# ============================================================================

echo "【完整功能演示】"
echo ""

echo "演示 1: 数学计算工作流"
echo "test-cli-new --output pretty calculate --expression \"10 * 10\""
echo "test-cli-new --output pretty calculate --expression \"100 / 5\""
echo "test-cli-new --output pretty calculate --expression \"2 ** 8\""
echo ""

echo "演示 2: 文本处理工作流"
echo "test-cli-new --output pretty reverse-text --text \"Hello from CLI\""
echo "test-cli-new --output pretty reverse-text --text \"CLI 反转测试\""
echo ""

echo "演示 3: 实用工具组合"
echo "echo \"Current time is:\""
echo "test-cli-new --output pretty get-current-time --format readable"
echo ""
echo "echo \"Calculation result:\""
echo "test-cli-new --output pretty calculate --expression \"2026 - 2000\""
echo ""
echo "echo \"Text processing:\""
echo "test-cli-new --output pretty echo-json --data \"All tests passed!\" --repeat 3"
echo ""

echo "=========================================="
echo "  验证命令清单完成"
echo "=========================================="
