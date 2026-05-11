#!/usr/bin/env python3
"""
MCP CLI Python 集成示例

此脚本演示如何在 Python 代码中集成和使用生成的 MCP CLI。
"""

import subprocess
import json
import sys
from pathlib import Path

class MCPCli:
    """MCP CLI 包装类"""

    def __init__(self, cli_name: str = "demo-mcp-cli"):
        """初始化 MCP CLI

        Args:
            cli_name: CLI 命令名称
        """
        self.cli_name = cli_name

    def call_tool(self, tool_name: str, args: dict, output_format: str = "json") -> dict | None:
        """调用 MCP 工具

        Args:
            tool_name: 工具名称
            args: 工具参数
            output_format: 输出格式 (json/pretty)

        Returns:
            响应结果字典，失败返回 None
        """
        # 构建命令
        cmd = [self.cli_name, "--output", output_format, tool_name]

        # 添加参数
        for key, value in args.items():
            cmd.extend([f"--{key}", str(value)])

        # 执行命令
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=True
            )

            # 解析输出
            output = json.loads(result.stdout)

            if 'error' in output:
                print(f"❌ 错误: {output['error']}")
                return None

            return output

        except subprocess.CalledProcessError as e:
            print(f"❌ 命令执行失败: {e}")
            if e.stderr:
                print(f"   stderr: {e.stderr}")
            return None
        except json.JSONDecodeError as e:
            print(f"❌ JSON 解析失败: {e}")
            print(f"   stdout: {e.stdout if hasattr(e, 'stdout') else 'N/A'}")
            return None

    def get_weather(self, city: str, unit: str = "celsius") -> str | None:
        """查询天气

        Args:
            city: 城市名称
            unit: 温度单位 (celsius/fahrenheit)

        Returns:
            天气信息文本
        """
        result = self.call_tool("get-weather", {
            "city": city,
            "unit": unit
        }, "json")

        if result:
            content = result.get('result', {}).get('content', [])
            if content:
                return content[0].get('text')

        return None

    def calculate(self, expression: str) -> str | None:
        """执行计算

        Args:
            expression: 数学表达式

        Returns:
            计算结果文本
        """
        result = self.call_tool("calculate", {
            "expression": expression
        }, "json")

        if result:
            content = result.get('result', {}).get('content', [])
            if content:
                return content[0].get('text')

        return None

    def get_time(self, timezone: str = "UTC") -> str | None:
        """获取时间

        Args:
            timezone: 时区

        Returns:
            时间信息文本
        """
        result = self.call_tool("get_time", {
            "timezone": timezone
        }, "json")

        if result:
            content = result.get('result', {}).get('content', [])
            if content:
                return content[0].get('text')

        return None

    def greet(self, name: str, language: str = "zh") -> str | None:
        """生成问候语

        Args:
            name: 名字
            language: 语言 (zh/en/ja)

        Returns:
            问候语文本
        """
        result = self.call_tool("greet", {
            "name": name,
            "language": language
        }, "json")

        if result:
            content = result.get('result', {}).get('content', [])
            if content:
                return content[0].get('text')

        return None


def main():
    """主函数 - 演示 MCP CLI 的使用"""

    print("=" * 60)
    print("  MCP CLI Python 集成示例")
    print("=" * 60)
    print()

    # 创建 CLI 实例
    cli = MCPCli("demo-mcp-cli")

    # 示例 1: 查询天气
    print("📍 示例 1: 查询天气")
    print("-" * 60)
    cities = ["北京", "上海", "深圳"]
    for city in cities:
        weather = cli.get_weather(city)
        if weather:
            print(f"   {city}: {weather}")
    print()

    # 示例 2: 数学计算
    print("🔢 示例 2: 数学计算")
    print("-" * 60)
    expressions = ["2 + 2", "10 * 5", "100 / 4"]
    for expr in expressions:
        result = cli.calculate(expr)
        if result:
            print(f"   {result}")
    print()

    # 示例 3: 批量时间查询
    print("⏰ 示例 3: 多时区时间")
    print("-" * 60)
    timezones = ["UTC", "Asia/Shanghai", "America/New_York"]
    for tz in timezones:
        time_info = cli.get_time(tz)
        if time_info:
            print(f"   {time_info}")
    print()

    # 示例 4: 多语言问候
    print("👋 示例 4: 多语言问候")
    print("-" * 60)
    greetings = [
        ("张三", "zh"),
        ("Alice", "en"),
        ("太郎", "ja")
    ]
    for name, lang in greetings:
        greeting = cli.greet(name, lang)
        if greeting:
            print(f"   {greeting}")
    print()

    # 示例 5: 错误处理
    print("⚠️  示例 5: 错误处理")
    print("-" * 60)
    result = cli.call_tool("calculate", {
        "expression": "invalid / expression"
    })
    if result is None:
        print("   ✅ 正确处理了无效表达式")
    print()

    # 示例 6: 使用 JSON 输出
    print("📊 示例 6: JSON 输出处理")
    print("-" * 60)
    result = cli.call_tool("get-weather", {
        "city": "广州"
    }, "json")

    if result:
        print("   完整的 JSON 响应:")
        print("   " + json.dumps(result, indent=2, ensure_ascii=False))
    print()

    print("=" * 60)
    print("✅ 所有示例完成！")
    print("=" * 60)
    print()

    # 使用提示
    print("💡 使用提示:")
    print("   1. 确保 MCP 服务器正在运行 (python mcp_server_demo.py)")
    print("   2. 确保 CLI 已安装 (pip install -e .)")
    print("   3. 确保配置文件已设置 Cookie 认证")
    print("   4. 查看 MCPCli 类了解更多方法")
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 演示已中断")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        sys.exit(1)
