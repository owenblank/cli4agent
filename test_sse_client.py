#!/usr/bin/env python3
"""测试 SSE MCP 客户端"""

import sys
sys.path.insert(0, 'src')

from cli4agent.mcp.client import MCPClient

def test_sse_connection():
    """测试 SSE 连接"""
    print("Testing SSE MCP Client...")

    # 使用 HTTP MCP 服务器测试（模拟 SSE）
    # 注意：这需要服务器支持 /sse 端点

    try:
        with MCPClient(
            "http://localhost:9876/sse",
            auth_type="cookie",
            auth_token="local-test-session-123",
            timeout=10
        ) as client:
            print("[OK] Client created successfully")

            # 尝试初始化
            print("Attempting to initialize...")
            server_info = client.initialize()
            print(f"[OK] Initialize successful: {server_info}")

            # 列出工具
            print("Listing tools...")
            tools = client.list_tools()
            print(f"[OK] Found {len(tools)} tools")
            for tool in tools:
                print(f"  - {tool['name']}: {tool.get('description', 'No description')}")

    except Exception as e:
        print(f"[FAIL] Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_sse_connection()
