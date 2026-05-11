#!/bin/bash
# GitHub API CLI 测试脚本
# 演示如何使用 cli4agent 生成的 CLI 工具调用 GitHub API

set -e  # 遇到错误时退出

echo "=========================================="
echo "GitHub API CLI 测试"
echo "=========================================="
echo

# 检查是否已安装 CLI
if [ ! -d "github-cli" ]; then
    echo "错误: CLI 工具尚未生成"
    echo "请先运行: python -m cli4agent.cli from-openapi --openapi tests/fixtures/github-api-simple.yaml --output github-cli"
    exit 1
fi

# 安装 CLI（如果尚未安装）
echo "1. 安装 CLI 工具..."
cd github-cli
pip install -e . -q 2>/dev/null || echo "CLI 已安装或安装过程中出现警告"
cd ..

# 获取 CLI 命令名称
CLI_CMD="git_hub_api_v3__simplified_for_testing_-cli"

echo
echo "2. 测试无需认证的公开 API..."
echo "------------------------------------------"

# 测试 1: 获取公开用户信息
echo "测试 1.1: 获取 octocat 用户信息..."
$CLI_CMD get-user --username octocat 2>&1 | head -20 || echo "  → 失败"
echo

# 测试 2: 列出用户仓库
echo "测试 1.2: 列出 torvalds 的仓库（前 5 个）..."
$CLI_CMD list-user-repositories --username torvalds --per-page 5 2>&1 | head -30 || echo "  → 失败"
echo

# 测试 3: 获取仓库详情
echo "测试 1.3: 获取 torvalds/linux 仓库详情..."
$CLI_CMD get-repository --owner torvalds --repo linux 2>&1 | head -20 || echo "  → 失败"
echo

echo "3. 测试需要认证的 API..."
echo "------------------------------------------"

# 检查是否设置了 GitHub token
if [ -z "$GITHUB_TOKEN" ]; then
    echo "⚠️  未设置 GITHUB_TOKEN 环境变量"
    echo "   以下测试将被跳过（需要认证）"
    echo
    echo "   要测试需要认证的 API，请设置："
    echo "   export GITHUB_TOKEN=\"your_github_token_here\""
else
    echo "✓ 已检测到 GITHUB_TOKEN"
    echo

    # 测试 4: 获取认证用户信息
    echo "测试 2.1: 获取当前认证用户信息..."
    $CLI_CMD get-authenticated-user 2>&1 | head -20 || echo "  → 失败"
    echo

    # 测试 5: 列出 CLI 项目的 issues（如果存在）
    echo "测试 2.2: 列出仓库 issues（示例）..."
    $CLI_CMD list-issues --owner cli4agent --repo cli4agent --per-page 5 2>&1 || echo "  → 失败（仓库可能不存在或无权限）"
    echo

    # 询问是否创建测试 issue
    echo "⚠️  注意: 以下测试会创建真实的 GitHub issue"
    read -p "是否要创建测试 issue？(y/N) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        TEST_REPO=$(echo "test-repo-$(date +%s)")
        echo "测试 2.3: 创建测试 issue..."
        $CLI_CMD create-issue \
            --owner "$(whoami)" \
            --repo "$TEST_REPO" \
            --title "Test issue from CLI" \
            --body "This is a test issue created using cli4agent generated CLI" \
            2>&1 || echo "  → 失败（仓库可能不存在）"
        echo
    else
        echo "跳过创建 issue 测试"
    fi
fi

echo "=========================================="
echo "测试完成！"
echo "=========================================="
echo
echo "其他可用命令："
echo "  查看帮助: $CLI_CMD --help"
echo "  查看子命令帮助: $CLI_CMD <command> --help"
echo
echo "示例："
echo "  $CLI_CMD get-user --username <username>"
echo "  $CLI_CMD list-user-repositories --username <username> --per-page 10"
echo "  $CLI_CMD get-repository --owner <owner> --repo <repo>"
echo "  $CLI_CMD list-issues --owner <owner> --repo <repo> --state open"
echo "  $CLI_CMD get-issue --owner <owner> --repo <repo> --issue-number <number>"
