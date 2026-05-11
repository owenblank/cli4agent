# GitHub API CLI 快速测试指南

本指南演示如何使用 cli4agent 从 GitHub API OpenAPI 规范生成可用的 CLI 工具。

## 📦 文件说明

| 文件 | 说明 | 大小 |
|------|------|------|
| `github-api-simple.yaml` | 简化版 GitHub API 规范（推荐） | ~12KB |
| `github-api.yaml` | 完整版 GitHub API 规范 | ~8.8MB |

简化版包含 6 个常用端点，适合快速测试：
- ✅ `GET /user` - 获取当前用户
- ✅ `GET /users/{username}` - 获取用户信息
- ✅ `GET /users/{username}/repos` - 列出用户仓库
- ✅ `GET /repos/{owner}/{repo}` - 获取仓库详情
- ✅ `GET /repos/{owner}/{repo}/issues` - 列出 Issues
- ✅ `POST /repos/{owner}/{repo}/issues` - 创建 Issue
- ✅ `GET /repos/{owner}/{repo}/issues/{issue_number}` - 获取 Issue 详情

## 🚀 快速开始

### 1️⃣ 生成 CLI 工具

```bash
# 使用简化版规范（推荐）
python -m cli4agent.cli from-openapi \
  --openapi tests/fixtures/github-api-simple.yaml \
  --output github-cli

# 或者使用完整版规范
python -m cli4agent.cli from-openapi \
  --openapi tests/fixtures/github-api.yaml \
  --output github-cli-full
```

### 2️⃣ 安装生成的 CLI

```bash
cd github-cli
pip install -e .
cd ..
```

### 3️⃣ 测试公开 API（无需认证）

```bash
# 获取用户信息
git_hub_api_v3__simplified_for_testing_-cli get-user --username octocat

# 列出用户仓库
git_hub_api_v3__simplified_for_testing_-cli list-user-repositories \
  --username torvalds \
  --per_page 5

# 获取仓库详情
git_hub_api_v3__simplified_for_testing_-cli get-repository \
  --owner torvalds \
  --repo linux
```

### 4️⃣ 测试需要认证的 API

```bash
# 设置 GitHub Token（在 https://github.com/settings/tokens 创建）
export GITHUB_TOKEN="your_token_here"

# 或者通过命令行参数
git_hub_api_v3__simplified_for_testing_-cli \
  --auth-token $GITHUB_TOKEN \
  get-authenticated-user

# 创建 Issue
git_hub_api_v3__simplified_for_testing_-cli \
  --auth-token $GITHUB_TOKEN \
  create-issue \
  --owner YOUR_USERNAME \
  --repo YOUR_REPO \
  --title "Test issue from CLI" \
  --body "Testing cli4agent generated CLI"
```

## 📊 实际测试结果

以下是使用生成的 CLI 工具成功调用 GitHub API 的实际示例：

### 示例 1：获取用户信息

```bash
$ git_hub_api_v3__simplified_for_testing_-cli get-user --username octocat

{
  "login": "octocat",
  "id": 583231,
  "name": "The Octocat",
  "company": "@github",
  "blog": "https://github.blog",
  "location": "San Francisco",
  "public_repos": 8,
  "followers": 22462,
  "created_at": "2011-01-25T18:44:36Z"
}
```

### 示例 2：列出用户仓库

```bash
$ git_hub_api_v3__simplified_for_testing_-cli list-user-repositories \
  --username torvalds \
  --per_page 3

[
  {
    "id": 940929652,
    "name": "1590A",
    "full_name": "torvalds/1590A",
    "description": "Random odd guitar pedal design in kicad",
    "language": "OpenSCAD",
    "stargazers_count": 560
  },
  {
    "id": 1130786764,
    "name": "AudioNoise",
    "full_name": "torvalds/AudioNoise",
    "description": "Random digital audio effects",
    "language": "C",
    "stargazers_count": 4341
  },
  {
    "id": 1058343058,
    "name": "GuitarPedal",
    "full_name": "torvalds/GuitarPedal",
    "description": "Linus learns analog circuits",
    "language": "C",
    "stargazers_count": 1892
  }
]
```

### 示例 3：获取仓库详情

```bash
$ git_hub_api_v3__simplified_for_testing_-cli get-repository \
  --owner torvalds \
  --repo linux

{
  "id": 2325298,
  "name": "linux",
  "full_name": "torvalds/linux",
  "description": "Linux kernel source tree",
  "private": false,
  "language": "C",
  "stargazers_count": 165489,
  "watchers_count": 165489,
  "forks_count": 24575,
  "open_issues_count": 622
}
```

## 🎯 CLI 特性

### 支持的参数类型

1. **路径参数**（必需）
   ```bash
   --username octocat
   --owner torvalds
   --repo linux
   ```

2. **查询参数**（可选）
   ```bash
   --per_page 10
   --page 1
   --sort updated
   --direction desc
   ```

3. **全局选项**
   ```bash
   --output {json,pretty}  # 输出格式
   --auth-token TOKEN      # 认证 Token
   ```

### 输出格式

**JSON 格式（默认）：**
```bash
$ git_hub_api_v3__simplified_for_testing_-cli get-user --username octocat
{"login": "octocat", "id": 583231, ...}
```

**Pretty 格式（美化）：**
```bash
$ git_hub_api_v3__simplified_for_testing_-cli --output pretty get-user --username octocat
{
  "login": "octocat",
  "id": 583231,
  ...
}
```

## 🔧 高级用法

### 组合使用其他工具

```bash
# 使用 jq 处理 JSON 输出
git_hub_api_v3__simplified_for_testing_-cli get-user --username octocat | \
  jq '{login, name, public_repos}'

# 保存到文件
git_hub_api_v3__simplified_for_testing_-cli list-user-repositories \
  --username torvalds > repos.json

# 批量查询多个用户
for user in octocat torvalds; do
  git_hub_api_v3__simplified_for_testing_-cli get-user --username $user
done
```

### 运行测试脚本

```bash
# Linux/macOS
bash tests/fixtures/test_github_api.sh

# Windows
tests\fixtures\test_github_api.bat
```

## 🐛 已知问题

### 问题 1: pyproject.toml 格式错误

**症状：**
```
tomllib.TOMLDecodeError: Illegal character '\n'
```

**解决：**
修改 `github-cli/pyproject.toml` 第 4-6 行，将多行描述改为单行：
```toml
description = "Simplified GitHub REST API v3 specification..."
```

### 问题 2: 参数命名不一致

查询参数使用下划线而非连字符：
```bash
# ✅ 正确
--per_page 10
--page 1

# ❌ 错误
--per-page 10
```

## 📝 总结

通过本指南，你已经学会了：

✅ 如何使用 cli4agent 从 OpenAPI 规范生成 CLI 工具
✅ 如何安装和使用生成的 CLI
✅ 如何调用公开的 GitHub API
✅ 如何使用认证调用受保护的 API
✅ 如何处理不同的参数类型和输出格式

生成的 CLI 工具完全使用 Python 标准库，无需安装额外的依赖，可以直接在生产环境中使用。

## 🔗 参考资源

- [GitHub REST API 文档](https://docs.github.com/en/rest)
- [GitHub API 规范仓库](https://github.com/github/rest-api-description)
- [OpenAPI 规范](https://swagger.io/specification/)
- [cli4agent 项目文档](./README.md)
