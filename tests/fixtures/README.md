# GitHub API CLI 测试指南

本指南说明如何使用简化的 GitHub API OpenAPI 规范测试 cli4agent 生成的 CLI 工具。

## 文件说明

- **github-api-simple.yaml** - 简化版 GitHub API 规范（约 12KB）
  - 包含 6 个常用端点：
    - `GET /user` - 获取当前认证用户信息
    - `GET /users/{username}` - 获取指定用户信息
    - `GET /users/{username}/repos` - 列出用户仓库
    - `GET /repos/{owner}/{repo}` - 获取仓库详情
    - `GET /repos/{owner}/{repo}/issues` - 列出仓库 Issues
    - `POST /repos/{owner}/{repo}/issues` - 创建 Issue
    - `GET /repos/{owner}/{repo}/issues/{issue_number}` - 获取 Issue 详情

- **github-api.yaml** - 完整的 GitHub API 规范（约 8.8MB）
  - 从 https://github.com/github/rest-api-description 获取
  - 包含所有 GitHub REST API 端点

## 快速开始

### 1. 生成 CLI 工具

```bash
# 使用简化版规范生成 CLI
cli4agent from-openapi --openapi tests/fixtures/github-api-simple.yaml --output github-cli

# 使用完整版规范生成 CLI（较大）
cli4agent from-openapi --openapi tests/fixtures/github-api.yaml --output github-cli-full
```

### 2. 配置认证

创建 GitHub Personal Access Token：
1. 访问 https://github.com/settings/tokens
2. 点击 "Generate new token (classic)"
3. 选择所需的权限（至少 `public_repo` 或 `repo`）
4. 复制生成的 token

```bash
# 设置 token 为环境变量
export GITHUB_TOKEN="your_github_token_here"

# 或者通过配置文件设置
github-cli config set bearerAuth "your_github_token_here"
```

### 3. 测试公开 API（无需认证）

```bash
# 获取公开用户信息
github-cli get-user --username octocat

# 列出公开仓库
github-cli list-user-repositories --username octocat

# 获取仓库详情
github-cli get-repository --owner octocat --repo Hello-World

# 列出仓库的 Issues
github-cli list-issues --owner cli4agent --repo cli4agent
```

### 4. 测试需要认证的 API

```bash
# 获取当前认证用户信息
github-cli get-authenticated-user

# 创建 Issue
github-cli create-issue \
  --owner cli4agent \
  --repo cli4agent \
  --title "Test issue from CLI" \
  --body "This is a test issue created using the generated CLI tool" \
  --labels bug,enhancement

# 获取特定 Issue
github-cli get-issue --owner cli4agent --repo cli4agent --issue-number 1
```

## 生成的 CLI 特性

### 支持的参数类型

1. **路径参数**（必需）
   ```bash
   github-cli get-user --username octocat
   ```

2. **查询参数**（可选）
   ```bash
   github-cli list-user-repositories \
     --username octocat \
     --type owner \
     --sort updated \
     --direction desc \
     --per-page 50 \
     --page 1
   ```

3. **请求体**（JSON 格式）
   ```bash
   github-cli create-issue \
     --owner cli4agent \
     --repo cli4agent \
     --data '{"title":"Bug report","body":"Found a bug"}'
   ```

### 配置管理

```bash
# 查看当前配置
github-cli config list

# 设置认证 token
github-cli config set bearerAuth "your_token"

# 设置 API 基础 URL（如使用 GitHub Enterprise）
github-cli config set base_url "https://github.yourcompany.com/api/v3"
```

## 高级用法

### 批量操作

```bash
# 获取多个用户的仓库列表
for user in user1 user2 user3; do
    github-cli list-user-repositories --username $user
done
```

### 与其他工具集成

```bash
# 使用 jq 处理输出
github-cli get-user --username octocat | jq '{login, name, public_repos}'

# 输出到文件
github-cli list-user-repositories --username octocat > repos.json

# 使用 xargs 创建多个 issues
cat issues.txt | xargs -I {} github-cli create-issue \
  --owner cli4agent \
  --repo cli4agent \
  --title {}
```

## 测试场景

### 场景 1: 探索 GitHub 用户

```bash
# 1. 获取用户信息
github-cli get-user --username torvalds

# 2. 列出其公开仓库
github-cli list-user-repositories --username torvalds --per-page 100

# 3. 获取特定仓库详情
github-cli get-repository --owner torvalds --repo linux
```

### 场景 2: Issue 管理

```bash
# 1. 列出项目的 open issues
github-cli list-issues \
  --owner cli4agent \
  --repo cli4agent \
  --state open \
  --sort created \
  --per-page 20

# 2. 创建新 issue
github-cli create-issue \
  --owner cli4agent \
  --repo cli4agent \
  --title "Feature request: Add support for GitHub Enterprise" \
  --body "It would be great to support GitHub Enterprise instances." \
  --labels enhancement

# 3. 查看创建的 issue
github-cli get-issue --owner cli4agent --repo cli4agent --issue-number 42
```

### 场景 3: 仓库监控

```bash
# 监控仓库更新
watch -n 300 'github-cli get-repository --owner cli4agent --repo cli4agent | jq "{name, updated_at, open_issues_count}"'
```

## 常见问题

### Q: 如何处理速率限制？
A: GitHub API 对认证请求有 5000 次/小时的限制，未认证请求为 60 次/小时。建议始终设置 token。

### Q: 如何使用 GitHub Enterprise？
A: 修改配置文件中的 `base_url`：
```bash
github-cli config set base_url "https://github.yourcompany.com/api/v3"
```

### Q: 生成的 CLI 支持哪些功能？
A:
- ✅ RESTful API 调用
- ✅ 认证（Bearer token）
- ✅ 参数验证
- ✅ JSON 输出格式
- ✅ 配置管理
- ❌ WebSocket/Stream API
- ❌ GraphQL API
- ❌ Webhook 处理

## 扩展建议

如果需要更多 GitHub API 功能，可以：
1. 使用完整的 `github-api.yaml` 规范
2. 从官方获取最新规范：https://github.com/github/rest-api-description
3. 根据需求自定义 OpenAPI 规范

## 参考资源

- [GitHub REST API 文档](https://docs.github.com/en/rest)
- [GitHub API 规范仓库](https://github.com/github/rest-api-description)
- [OpenAPI 规范](https://swagger.io/specification/)
