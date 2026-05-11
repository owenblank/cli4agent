#!/bin/bash
# MCP CLI 使用演示脚本
# 此脚本演示如何使用生成的 MCP CLI 工具

set -e

echo "========================================"
echo "   MCP Cookie 认证 CLI 演示"
echo "========================================"
echo ""

# 检查 CLI 是否已安装
if ! command -v demo-mcp-cli &> /dev/null; then
    echo "❌ 错误: demo-mcp-cli 未安装"
    echo ""
    echo "请先运行以下命令安装:"
    echo "  cd demo-mcp-cli"
    echo "  pip install -e ."
    echo ""
    exit 1
fi

echo "✅ 找到 CLI: demo-mcp-cli"
echo ""

# 检查配置文件
CONFIG_FILE="$HOME/.config/demo-mcp-cli/config.json"
if [ ! -f "$CONFIG_FILE" ]; then
    echo "⚠️  配置文件不存在，创建中..."
    mkdir -p "$HOME/.config/demo-mcp-cli"
    cat > "$CONFIG_FILE" << 'EOF'
{
  "base_url": "http://localhost:8766",
  "auth_type": "cookie",
  "auth_token": "demo-session-abc123",
  "timeout": 30
}
EOF
    echo "✅ 配置文件已创建: $CONFIG_FILE"
else
    echo "✅ 配置文件已存在: $CONFIG_FILE"
fi

echo ""
echo "========================================"
echo "📋 示例 1: 查询天气"
echo "========================================"
demo-mcp-cli --output pretty get-weather --city "北京"
echo ""

echo "========================================"
echo "📋 示例 2: 查询多个城市"
echo "========================================"
for city in "上海" "广州" "深圳"; do
    echo "📍 $city:"
    demo-mcp-cli --output json get-weather --city "$city" | jq -r '.result.content[0].text'
    echo ""
done

echo "========================================"
echo "📋 示例 3: 数学计算"
echo "========================================"
demo-mcp-cli --output pretty calculate --expression "123 + 456"
demo-mcp-cli --output pretty calculate --expression "100 * 5"
echo ""

echo "========================================"
echo "📋 示例 4: 获取时间"
echo "========================================"
demo-mcp-cli --output pretty get-time --timezone "Asia/Shanghai"
echo ""

echo "========================================"
echo "📋 示例 5: 问候语"
echo "========================================"
demo-mcp-cli --output pretty greet --name "张三" --language "zh"
demo-mcp-cli --output pretty greet --name "Alice" --language "en"
echo ""

echo "========================================"
echo "📋 示例 6: 回显文本"
echo "========================================"
demo-mcp-cli --output pretty echo --text "Hello from MCP CLI!"
echo ""

echo "========================================"
echo "✅ 所有演示完成！"
echo "========================================"
echo ""
echo "💡 提示:"
echo "   - 使用 --output json 获取 JSON 格式输出"
echo "   - 使用 --output pretty 获取美化输出"
echo "   - 查看更多命令: demo-mcp-cli --help"
echo ""
