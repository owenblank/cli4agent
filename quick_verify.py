#!/usr/bin/env python3
"""
本地 MCP Cookie 认证快速验证脚本

一键启动 MCP 服务器、生成 CLI 并进行完整测试。
"""

import json
import subprocess
import sys
import time
from pathlib import Path

def run_command(cmd, description):
    """运行命令并显示结果"""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print(f"{'='*60}")
    print(f"命令: {cmd}")
    print()

    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            print(f"[OK] {description}")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print(f"[FAIL] {description}")
            if result.stderr:
                print(f"错误: {result.stderr}")
            return False
    except Exception as e:
        print(f"[ERROR] {description}: {e}")
        return False

def main():
    print("="*60)
    print("  本地 MCP Cookie 认证快速验证")
    print("="*60)
    print()
    print("这个脚本将:")
    print("1. 启动本地 MCP 服务器（带 Cookie 认证）")
    print("2. 生成 CLI 工具")
    print("3. 安装和配置 CLI")
    print("4. 测试所有功能")
    print()

    # 检查当前目录
    if not Path("local_mcp_server.py").exists():
        print("[ERROR] 找不到 local_mcp_server.py")
        print("请在包含 local_mcp_server.py 的目录中运行此脚本")
        return 1

    # 步骤 1: 启动 MCP 服务器
    print("\n" + "="*60)
    print("  步骤 1/5: 启动 MCP 服务器")
    print("="*60)

    server_process = subprocess.Popen(
        [sys.executable, "local_mcp_server.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    print("正在启动 MCP 服务器...")
    time.sleep(3)  # 等待服务器启动

    # 测试服务器是否启动成功
    try:
        result = subprocess.run(
            'curl -X POST http://localhost:9876 -H "Content-Type: application/json" -d "{\\"jsonrpc\\": \\"2.0\\", \\"id\\": 1, \\"method\\": \\"initialize\\"}"',
            shell=True,
            capture_output=True,
            text=True,
            timeout=5
        )

        if "Local Test MCP Server" in result.stdout:
            print("[OK] MCP 服务器启动成功")
            print("服务器地址: http://localhost:9876")
            print("Session ID: local-test-session-123")
        else:
            print("[FAIL] MCP 服务器启动失败")
            server_process.kill()
            return 1
    except Exception as e:
        print(f"[ERROR] 无法连接到 MCP 服务器: {e}")
        server_process.kill()
        return 1

    # 步骤 2: 生成 CLI
    print("\n" + "="*60)
    print("  步骤 2/5: 生成 CLI 工具")
    print("="*60)

    success = run_command(
        'cli4agent from-mcp --mcp-url http://localhost:9876 --auth-type cookie --auth-token local-test-session-123 --output local-mcp-cli',
        "生成 CLI 工具"
    )

    if not success:
        server_process.kill()
        return 1

    # 步骤 3: 安装 CLI
    print("\n" + "="*60)
    print("  步骤 3/5: 安装 CLI 工具")
    print("="*60)

    success = run_command(
        'cd local-mcp-cli && pip install -e .',
        "安装 CLI 工具"
    )

    if not success:
        server_process.kill()
        return 1

    # 步骤 4: 配置认证
    print("\n" + "="*60)
    print("  步骤 4/5: 配置 Cookie 认证")
    print("="*60)

    config_dir = Path("C:/Users/Administrator/AppData/Roaming/local_mcp_cli")
    config_dir.mkdir(parents=True, exist_ok=True)

    config_file = config_dir / "config.json"
    config_data = {
        "base_url": "http://localhost:9876",
        "auth_type": "cookie",
        "auth_token": "local-test-session-123",
        "timeout": 30
    }

    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=2, ensure_ascii=False)

    print(f"[OK] 配置文件已创建: {config_file}")
    print(f"配置内容: {json.dumps(config_data, indent=2)}")

    # 步骤 5: 测试 CLI 功能
    print("\n" + "="*60)
    print("  步骤 5/5: 测试 CLI 功能")
    print("="*60)

    tests = [
        ('local-mcp-cli --help', '查看帮助信息'),
        ('local-mcp-cli --output pretty calculate --expression "100 + 250"', '测试计算工具'),
        ('local-mcp-cli --output pretty reverse-text --text "Hello World!"', '测试文本反转'),
        ('local-mcp-cli --output pretty get-current-time', '测试时间获取'),
        ('local-mcp-cli --output pretty echo-json --data "Test" --repeat 2', '测试JSON回显'),
    ]

    passed = 0
    failed = 0

    for cmd, description in tests:
        print(f"\n测试: {description}")
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:
                print(f"[OK] {description}")
                if result.stdout:
                    # 只显示关键信息
                    lines = result.stdout.strip().split('\n')
                    if len(lines) > 5:
                        print(f"输出: {lines[2]}")  # 显示主要结果行
                    else:
                        print(f"输出:\n{result.stdout}")
                passed += 1
            else:
                print(f"[FAIL] {description}")
                if result.stderr:
                    print(f"错误: {result.stderr}")
                failed += 1
        except Exception as e:
            print(f"[ERROR] {description}: {e}")
            failed += 1

    # 测试认证失败
    print(f"\n测试: Cookie 认证失败（使用错误的 session ID）")
    wrong_config = config_data.copy()
    wrong_config["auth_token"] = "wrong-session-id"

    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(wrong_config, f, indent=2)

    result = subprocess.run(
        'local-mcp-cli calculate --expression "1 + 1"',
        shell=True,
        capture_output=True,
        text=True,
        timeout=10
    )

    if "401" in result.stdout or "Unauthorized" in result.stdout or result.returncode != 0:
        print("[OK] 认证失败被正确拒绝")
        passed += 1
    else:
        print("[FAIL] 应该返回认证错误")
        failed += 1

    # 恢复正确配置
    with open(config_file, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=2)

    # 停止服务器
    print("\n" + "="*60)
    print("  停止 MCP 服务器")
    print("="*60)
    server_process.terminate()
    server_process.wait(timeout=5)
    print("[OK] MCP 服务器已停止")

    # 总结
    print("\n" + "="*60)
    print("  测试结果总结")
    print("="*60)
    print(f"总测试数: {passed + failed}")
    print(f"通过: {passed} ✅")
    print(f"失败: {failed} ❌")

    if failed == 0:
        print("\n[SUCCESS] 所有测试通过！MCP Cookie 认证功能完全正常！")
        print("\n验证结果:")
        print("  ✅ MCP 服务器支持 Cookie 认证")
        print("  ✅ cli4agent 成功生成 CLI")
        print("  ✅ 生成的 CLI 支持配置文件认证")
        print("  ✅ CLI 正确发送 Cookie header")
        print("  ✅ Cookie 认证成功/失败正确处理")
        print("  ✅ 所有工具调用功能正常")
        return 0
    else:
        print(f"\n[WARN] {failed} 个测试失败")
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n[INTERRUPTED] 用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] {e}")
        sys.exit(1)