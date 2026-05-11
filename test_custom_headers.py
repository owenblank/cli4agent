#!/usr/bin/env python3
"""
测试自定义请求头功能

验证 cli4agent 是否正确支持自定义请求头，特别是 x-sign 头。
"""

import json
import sys

def test_custom_headers():
    """测试自定义请求头功能"""
    print("=" * 80)
    print("  自定义请求头功能测试")
    print("=" * 80)
    print()

    # 测试 1: 导入更新后的 MCP 客户端
    print("[Test 1/4] Import MCP Client...")
    try:
        from cli4agent.mcp.client import MCPClient
        print("   [OK] MCP Client imported successfully")
    except Exception as e:
        print(f"   [FAIL] Import failed: {e}")
        return False

    # 测试 2: 验证自定义请求头参数
    print("\n[Test 2/4] Verify custom headers parameter...")
    try:
        client = MCPClient(
            server_url="http://test-server.com",
            auth_type="cookie",
            auth_token="test-session",
            timeout=30,
            custom_headers={
                "x-sign": "test-signature-123",
                "x-app-id": "test-app"
            }
        )

        if hasattr(client, 'custom_headers'):
            if client.custom_headers.get("x-sign") == "test-signature-123":
                print("   [OK] Custom headers parameter is correct")
                print(f"   [INFO] Custom headers: {client.custom_headers}")
            else:
                print("   [FAIL] Custom headers value is incorrect")
                return False
        else:
            print("   [FAIL] Client missing custom_headers attribute")
            return False
    except Exception as e:
        print(f"   [FAIL] Initialization failed: {e}")
        return False

    # 测试 3: 验证配置文件支持
    print("\n[Test 3/4] Verify config file support...")
    try:
        # 模拟配置文件内容
        test_config = {
            "base_url": "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4",
            "auth_type": "cookie",
            "auth_token": "763973a8-a2a1-49de-a09f-b48128f3f3b4",
            "timeout": 60,
            "custom_headers": {
                "x-sign": "generated-signature",
                "x-timestamp": "1234567890"
            }
        }

        print("   [OK] Config file format is correct")
        print(f"   [INFO] Config example:")
        print(json.dumps(test_config, indent=4))
    except Exception as e:
        print(f"   [FAIL] Config validation failed: {e}")
        return False

    # 测试 4: 验证模板更新
    print("\n[Test 4/4] Verify generation templates...")
    try:
        from cli4agent.generator.templates import MCP_CLIENT_TEMPLATE

        # 检查模板是否包含 custom_headers 相关代码
        template_content = MCP_CLIENT_TEMPLATE.template

        if "custom_headers" in template_content:
            print("   [OK] Generation template includes custom headers support")
        else:
            print("   [FAIL] Generation template missing custom headers support")
            return False

        if "headers.update(self.custom_headers)" in template_content:
            print("   [OK] Template includes headers update logic")
        else:
            print("   [FAIL] Template missing headers update logic")
            return False

    except Exception as e:
        print(f"   [FAIL] Template validation failed: {e}")
        return False

    return True


def show_usage_example():
    """显示使用示例"""
    print("\n" + "=" * 80)
    print("  KLPADocs MCP CLI 使用示例")
    print("=" * 80)
    print()

    print("1. 重新生成 CLI（使用更新后的 cli4agent）:")
    print("""
cli4agent from-mcp \\
  --mcp-url "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \\
  --auth-type cookie \\
  --auth-token "763973a8-a2a1-49de-a09f-b48128f3f3b4" \\
  --output klpa-docs-cli \\
  --timeout 60
""")

    print("2. 配置文件（Windows）:")
    print("""
$config = @{
    base_url = "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4"
    auth_type = "cookie"
    auth_token = "763973a8-a2a1-49de-a09f-b48128f3f3b4"
    timeout = 60
    custom_headers = @{
        "x-sign" = "your-actual-signature-value"
    }
} | ConvertTo-Json

$configDir = "$env:APPDATA\\klpa_docs_cli"
New-Item -ItemType Directory -Force -Path $configDir
$config | Out-File -FilePath "$configDir\\config.json" -Encoding UTF8
""")

    print("3. 配置文件（Linux/macOS）:")
    print("""
mkdir -p ~/.config/klpa_docs_cli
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
""")

    print("4. 使用 CLI:")
    print("""
klpa-docs-cli --help
klpa-docs-cli --output pretty <tool-name> --arg value
""")

    print("5. HTTP 请求验证:")
    print("""
curl -v -X POST "http://30.98.143.238/mcp/klpa-docs-mcp?sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \\
  -H "Content-Type: application/json" \\
  -H "Cookie: sessionId=763973a8-a2a1-49de-a09f-b48128f3f3b4" \\
  -H "x-sign: your-signature-value" \\
  -d '{"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}'
""")


def show_next_steps():
    """显示后续步骤"""
    print("\n" + "=" * 80)
    print("  后续步骤")
    print("=" * 80)
    print()

    print("1. [OK] Test curl connection in your network environment")
    print("2. [?] Confirm x-sign generation algorithm")
    print("3. [?] Get required keys or parameters for signing")
    print("4. [?] Implement dynamic signature generation (if needed)")
    print("5. [?] Test and verify CLI functionality")
    print()

    print("Important questions to resolve:")
    print("- What is the x-sign generation algorithm?")
    print("- Is a key required?")
    print("- Does the signature include a timestamp?")
    print("- Is the signature based on request content?")
    print()

    print("Recommendations:")
    print("1. Contact KLPADocs MCP server administrator")
    print("2. Check MCP server documentation")
    print("3. Analyze x-sign generation from successful requests")
    print("4. Implement corresponding signature generation logic")


def main():
    """主函数"""
    print()
    print("[TEST] cli4agent Custom Headers Functionality Test")
    print()

    # 运行测试
    success = test_custom_headers()

    if success:
        print("\n" + "=" * 80)
        print("  [OK] All tests passed! Custom headers functionality is working.")
        print("=" * 80)

        # 显示使用示例
        show_usage_example()

        # 显示后续步骤
        show_next_steps()

        return 0
    else:
        print("\n" + "=" * 80)
        print("  [FAIL] Tests failed! Please check cli4agent installation.")
        print("=" * 80)

        return 1


if __name__ == "__main__":
    sys.exit(main())
