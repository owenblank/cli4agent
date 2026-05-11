#!/usr/bin/env python3
"""
KLPADocs MCP 服务器测试和 CLI 生成演示

这个脚本演示如何使用真实的 KLPADocs MCP 服务器参数：
- URL: http://30.98.143.238/mcp/klpa-docs-mcp
- Session ID: 763973a8-a2a1-49de-a09f-b48128f3f3b4
"""

import json
import subprocess
import sys
from pathlib import Path

# 真实的 MCP 服务器参数
MCP_SERVER_URL = "http://30.98.143.238/mcp/klpa-docs-mcp"
SESSION_ID = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
CLI_NAME = "klpa-docs-cli"
OUTPUT_DIR = Path("D:/workspace/cli4agent-master") / CLI_NAME

print("=" * 80)
print("  KLPADocs MCP CLI 生成演示")
print("=" * 80)
print(f"[INFO] MCP Server URL: {MCP_SERVER_URL}")
print(f"[INFO] Session ID: {SESSION_ID}")
print(f"[INFO] Output Directory: {OUTPUT_DIR}")
print()

# ============================================================================
# 步骤 1: 测试 MCP 服务器连接
# ============================================================================

print("[1/6] 测试 MCP 服务器连接...")

test_commands = [
    # Initialize 请求
    f'curl -X POST "{MCP_SERVER_URL}?sessionId={SESSION_ID}" '
    f'-H "Content-Type: application/json" '
    f'-H "Cookie: sessionId={SESSION_ID}" '
    f'-d \'{{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {{}}}}\'',

    # Tools/list 请求
    f'curl -X POST "{MCP_SERVER_URL}?sessionId={SESSION_ID}" '
    f'-H "Content-Type: application/json" '
    f'-H "Cookie: sessionId={SESSION_ID}" '
    f'-d \'{{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {{}}}}\''
]

print("\n请手动运行以下命令测试连接（在你的网络环境中）:")
for i, cmd in enumerate(test_commands, 1):
    print(f"\n{i}. {cmd}")

print("\n" + "-" * 80)

# ============================================================================
# 步骤 2: 生成 CLI（在可以访问 MCP 服务器的环境中）
# ============================================================================

print("\n[2/6] CLI 生成命令（在你的网络环境中运行）:")

generate_command = (
    f'cli4agent from-mcp '
    f'--mcp-url "{MCP_SERVER_URL}?sessionId={SESSION_ID}" '
    f'--auth-type cookie '
    f'--auth-token "{SESSION_ID}" '
    f'--output {CLI_NAME} '
    f'--timeout 60'
)

print(f"\n{generate_command}")

print("\n预期输出:")
print("""
Connecting to MCP server: http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=...
Found N tools
Generating CLI to: klpa-docs-cli
[OK] Generated CLI: klpa-docs-cli
  Location: klpa-docs-cli
""")

# ============================================================================
# 步骤 3: 安装 CLI
# ============================================================================

print("\n[3/6] CLI 安装命令:")

install_commands = f"""
cd {CLI_NAME}
pip install -e .

# 或使用 uv（更快）
uv pip install -e .
"""

print(install_commands)

# ============================================================================
# 步骤 4: 配置 Cookie 认证
# ============================================================================

print("\n[4/6] 配置 Cookie 认证:")

# Windows 配置
windows_config = f"""
# Windows PowerShell
$config = @{{
    base_url = "{MCP_SERVER_URL}?sessionId={SESSION_ID}"
    auth_type = "cookie"
    auth_token = "{SESSION_ID}"
    timeout = 60
}} | ConvertTo-Json

$configDir = "$env:APPDATA\\{CLI_NAME.replace('-', '_')}"
New-Item -ItemType Directory -Force -Path $configDir
$config | Out-File -FilePath "$configDir\\config.json" -Encoding UTF8

# 验证配置
cat "$env:APPDATA\\{CLI_NAME.replace('-', '_')}\\config.json"
"""

# Linux/macOS 配置
linux_config = f"""
# Linux/macOS
mkdir -p ~/.config/{CLI_NAME.replace('-', '_')}
cat > ~/.config/{CLI_NAME.replace('-', '_')}/config.json << 'EOF'
{{
  "base_url": "{MCP_SERVER_URL}?sessionId={SESSION_ID}",
  "auth_type": "cookie",
  "auth_token": "{SESSION_ID}",
  "timeout": 60
}}
EOF

# 验证配置
cat ~/.config/{CLI_NAME.replace('-', '_')}/config.json
"""

print("Windows 配置:")
print(windows_config)

print("\nLinux/macOS 配置:")
print(linux_config)

# ============================================================================
# 步骤 5: 使用 CLI
# ============================================================================

print("\n[5/6] 使用 CLI 工具:")

usage_examples = f"""
# 查看帮助
{CLI_NAME} --help

# 查看可用工具
{CLI_NAME} --help

# 调用具体工具（示例，实际工具名称取决于 MCP 服务器）
{CLI_NAME} --output pretty <tool-name> --arg value

# 查看具体工具帮助
{CLI_NAME} <tool-name> --help

# 使用不同的输出格式
{CLI_NAME} --output json <tool-name> --arg value
{CLI_NAME} --output pretty <tool-name> --arg value
"""

print(usage_examples)

# ============================================================================
# 步骤 6: 验证 HTTP 请求
# ============================================================================

print("\n[6/6] 验证 HTTP 请求格式:")

http_request = f"""
# 生成的 CLI 会自动发送如下 HTTP 请求：

POST /mcp/klpa-docs-mcp?sessionId={SESSION_ID} HTTP/1.1
Host: 30.98.143.238
Content-Type: application/json
Cookie: sessionId={SESSION_ID}

{{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {{"name": "<tool-name>", "arguments": {{...}}}}}}

# 使用 curl 验证
curl -v -X POST "{MCP_SERVER_URL}?sessionId={SESSION_ID}" \\
  -H "Content-Type: application/json" \\
  -H "Cookie: sessionId={SESSION_ID}" \\
  -d '{{"jsonrpc": "2.0", "id": 99, "method": "tools/call", "params": {{"name": "<tool-name>", "arguments": {{}}}}}}'
"""

print(http_request)

# ============================================================================
# 故障排除
# ============================================================================

print("\n" + "=" * 80)
print("  故障排除")
print("=" * 80)

troubleshooting = """
## 问题 1: 连接超时

**错误**: Connection timeout
**原因**: MCP 服务器地址 (30.98.143.238) 只在内网可访问
**解决**: 确保你在能够访问该 MCP 服务器的网络环境中运行命令

## 问题 2: 401 Unauthorized

**错误**: HTTP error: 401 Unauthorized
**原因**: Session ID 无效或已过期
**解决**:
1. 检查配置文件中的 Session ID 是否正确
2. 确认 MCP 服务器是否接受该 Session ID
3. 尝试获取新的 Session ID

## 问题 3: 工具调用失败

**错误**: Unknown tool 或 Invalid arguments
**原因**: 工具名称或参数不正确
**解决**:
1. 使用 `{CLI_NAME} --help` 查看可用工具
2. 使用 `{CLI_NAME} <tool-name> --help` 查看工具参数
3. 参考 MCP 服务器文档了解正确的工具用法

## 问题 4: 配置文件未生效

**错误**: CLI 仍然提示未认证
**原因**: 配置文件路径或格式错误
**解决**:
1. 检查配置文件路径是否正确
2. 验证配置文件 JSON 格式是否正确
3. 确认配置文件包含正确的 auth_type 和 auth_token
"""

print(troubleshooting)

# ============================================================================
# 完整工作流程脚本
# ============================================================================

print("\n" + "=" * 80)
print("  完整工作流程脚本")
print("=" * 80)

workflow_script = f"""#!/bin/bash
# KLPADocs MCP CLI 完整工作流程

set -e  # 遇到错误立即退出

echo "=========================================="
echo "  KLPADocs MCP CLI 工作流程"
echo "=========================================="

# 配置参数
MCP_SERVER_URL="{MCP_SERVER_URL}"
SESSION_ID="{SESSION_ID}"
CLI_NAME="{CLI_NAME}"

echo "[1/5] 生成 CLI..."
cli4agent from-mcp \\
  --mcp-url "$MCP_SERVER_URL?sessionId=$SESSION_ID" \\
  --auth-type cookie \\
  --auth-token "$SESSION_ID" \\
  --output $CLI_NAME \\
  --timeout 60

echo "[2/5] 安装 CLI..."
cd $CLI_NAME
pip install -e .

echo "[3/5] 配置认证..."
mkdir -p ~/.config/{CLI_NAME.replace('-', '_')}
cat > ~/.config/{CLI_NAME.replace('-', '_')}/config.json << EOF
{{
  "base_url": "$MCP_SERVER_URL?sessionId=$SESSION_ID",
  "auth_type": "cookie",
  "auth_token": "$SESSION_ID",
  "timeout": 60
}}
EOF

echo "[4/5] 验证配置..."
cat ~/.config/{CLI_NAME.replace('-', '_')}/config.json

echo "[5/5] 测试 CLI..."
$CLI_NAME --help

echo ""
echo "=========================================="
echo "  CLI 安装完成！"
echo "=========================================="
echo ""
echo "使用示例:"
echo "  $CLI_NAME --help"
echo "  $CLI_NAME <tool-name> --arg value"
echo ""
"""

print("\n保存为 workflow.sh 并运行:")
print("chmod +x workflow.sh && ./workflow.sh")

# ============================================================================
# 总结
# ============================================================================

print("\n" + "=" * 80)
print("  总结")
print("=" * 80)

summary = f"""
**MCP 服务器信息**:
- URL: {MCP_SERVER_URL}
- Session ID: {SESSION_ID}
- 认证方式: Cookie (sessionId)

**生成的 CLI**:
- 名称: {CLI_NAME}
- 位置: {OUTPUT_DIR}
- 配置文件: ~/{'.config/' if sys.platform != 'win32' else 'AppData/Roaming/'}{CLI_NAME.replace('-', '_')}/config.json

**主要功能**:
- 自动 Cookie 认证
- 工具发现和调用
- JSON 和 Pretty 输出格式
- 配置文件管理
- 跨平台支持

**下一步**:
1. 在可访问 MCP 服务器的网络环境中运行上述命令
2. 根据实际可用的工具调整使用方式
3. 集成到你的工作流程中

**获取帮助**:
- CLI 帮助: {CLI_NAME} --help
- 文档: README.md, MCP_QUICK_START.md
- 问题反馈: GitHub Issues
"""

print(summary)

print("\n" + "=" * 80)
print("  脚本执行完成")
print("=" * 80)
print("\n请在能够访问 MCP 服务器 (30.98.143.238) 的网络环境中运行上述命令。")
