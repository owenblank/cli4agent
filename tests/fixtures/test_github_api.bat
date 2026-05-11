@echo off
REM GitHub API CLI 测试脚本 (Windows)
REM 演示如何使用 cli4agent 生成的 CLI 工具调用 GitHub API

setlocal enabledelayedexpansion

echo ==========================================
echo GitHub API CLI 测试
echo ==========================================
echo.

REM 检查是否已安装 CLI
if not exist "github-cli" (
    echo 错误: CLI 工具尚未生成
    echo 请先运行: python -m cli4agent.cli from-openapi --openapi tests/fixtures/github-api-simple.yaml --output github-cli
    exit /b 1
)

REM 安装 CLI（如果尚未安装）
echo 1. 安装 CLI 工具...
cd github-cli
pip install -e . -q 2>nul || echo CLI 已安装或安装过程中出现警告
cd ..

echo.
echo 2. 测试无需认证的公开 API...
echo ------------------------------------------

REM 测试 1: 获取公开用户信息
echo 测试 1.1: 获取 octocat 用户信息...
git_hub_api_v3__simplified_for_testing_-cli get-user --username octocat
echo.

REM 测试 2: 列出用户仓库
echo 测试 1.2: 列出 torvalds 的仓库（前 5 个）...
git_hub_api_v3__simplified_for_testing_-cli list-user-repositories --username torvalds --per-page 5
echo.

REM 测试 3: 获取仓库详情
echo 测试 1.3: 获取 torvalds/linux 仓库详情...
git_hub_api_v3__simplified_for_testing_-cli get-repository --owner torvalds --repo linux
echo.

echo 3. 测试需要认证的 API...
echo ------------------------------------------

REM 检查是否设置了 GitHub token
if "%GITHUB_TOKEN%"=="" (
    echo ⚠️  未设置 GITHUB_TOKEN 环境变量
    echo    以下测试将被跳过（需要认证）
    echo.
    echo    要测试需要认证的 API，请设置：
    echo    set GITHUB_TOKEN=your_github_token_here
) else (
    echo ✓ 已检测到 GITHUB_TOKEN
    echo.

    REM 测试 4: 获取认证用户信息
    echo 测试 2.1: 获取当前认证用户信息...
    git_hub_api_v3__simplified_for_testing_-cli get-authenticated-user
    echo.

    REM 测试 5: 列出 CLI 项目的 issues（如果存在）
    echo 测试 2.2: 列出仓库 issues（示例）...
    git_hub_api_v3__simplified_for_testing_-cli list-issues --owner cli4agent --repo cli4agent --per-page 5
    echo.

    REM 询问是否创建测试 issue
    echo ⚠️  注意: 以下测试会创建真实的 GitHub issue
    set /p CREATE_ISSUE="是否要创建测试 issue？(y/N): "
    if /i "!CREATE_ISSUE!"=="y" (
        echo 测试 2.3: 创建测试 issue...
        REM 注意: 这需要一个真实存在的仓库
        echo 请手动运行以下命令创建 issue：
        echo git_hub_api_v3__simplified_for_testing_-cli create-issue --owner YOUR_OWNER --repo YOUR_REPO --title "Test" --body "Test body"
    ) else (
        echo 跳过创建 issue 测试
    )
)

echo.
echo ==========================================
echo 测试完成！
echo ==========================================
echo.
echo 其他可用命令：
echo   查看帮助: git_hub_api_v3__simplified_for_testing_-cli --help
echo   查看子命令帮助: git_hub_api_v3__simplified_for_testing_-cli ^<command^> --help
echo.
echo 示例：
echo   git_hub_api_v3__simplified_for_testing_-cli get-user --username ^<username^>
echo   git_hub_api_v3__simplified_for_testing_-cli list-user-repositories --username ^<username^> --per-page 10
echo   git_hub_api_v3__simplified_for_testing_-cli get-repository --owner ^<owner^> --repo ^<repo^>
echo   git_hub_api_v3__simplified_for_testing_-cli list-issues --owner ^<owner^> --repo ^<repo^> --state open
echo   git_hub_api_v3__simplified_for_testing_-cli get-issue --owner ^<owner^> --repo ^<repo^> --issue-number ^<number^>

endlocal
