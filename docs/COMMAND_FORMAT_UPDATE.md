# README.md 命令格式更新总结

**更新日期**: 2025-04-27
**更新原因**: 修复参数顺序问题，确保所有示例使用正确的命令格式

## 🔧 主要变更

### 1. 新增"重要：命令参数顺序"章节

在 README 中添加了专门的章节说明参数顺序的重要性：

**位置**: `## Features` 和 `## 安装` 之间

**核心内容**:
```bash
# 正确格式
cli-name [全局参数] [子命令] [子命令参数]

# 示例
my-cli --auth-token "xxx" --output pretty subcommand --raw-data data.json
```

### 2. 更新快速预览部分

**更新前**:
```bash
dashscope-cli create-chat-completion \
  --auth-token "sk-your-api-key" \
  --raw-data '{"model": "qwen-max", "messages": [{"role": "user", "content": "你好"}]}'
```

**更新后**:
```bash
# 1. 生成并安装 CLI
cd dashscope-cli
uv pip install -e .

# 2. 使用正确的参数顺序调用
dashscope-cli --auth-token "sk-your-api-key" --output pretty create-chat-completion \
  --raw-data request.json

# 3. 或者使用 JSON 文件（推荐）
cat > request.json << EOF
{
  "model": "qwen-max",
  "messages": [{"role": "user", "content": "你好"}]
}
EOF

dashscope-cli --auth-token "sk-your-api-key" --output pretty create-chat-completion \
  --raw-data request.json
```

### 3. 更新所有认证场景示例

#### GitHub API
**更新前**:
```bash
github-cli get-user --auth-token "ghp_xxx"
```

**更新后**:
```bash
github-cli --auth-token "ghp_xxx" --output pretty get-user
```

#### Stripe API
**更新前**:
```bash
stripe-cli get-customers --api-key "sk_test_1234567890"
```

**更新后**:
```bash
stripe-cli --api-key "sk_test_1234567890" --output pretty get-customers
```

#### Basic Auth
**更新前**:
```bash
internal-cli get-data --auth-token "YWRtaW46c2VjcmV0MTIz"
```

**更新后**:
```bash
internal-cli --auth-token "YWRtaW46c2VjcmV0MTIz" --output pretty get-data
```

#### DashScope API
**更新前**:
```bash
dashscope-cli create-chat-completion \
  --auth-token "sk-xxx" \
  --raw-data '{...}' \
  -o pretty
```

**更新后**:
```bash
# 先创建 JSON 文件
cat > request.json << EOF
{...}
EOF

# 使用正确的参数顺序
dashscope-cli --auth-token "sk-xxx" --output pretty create-chat-completion --raw-data request.json
```

### 4. 更新安全最佳实践部分

**更新前**:
```bash
export MY_API_TOKEN="secret-token"
my-cli get-users --auth-token "$MY_API_TOKEN"
```

**更新后**:
```bash
export MY_API_TOKEN="secret-token"
my-cli --auth-token "$MY_API_TOKEN" --output json get-users
```

### 5. 更新快速参考部分

**输出选项**:
```bash
# 更新前
my-cli -o pretty command --param value

# 更新后
my-cli --output pretty command --param value
```

**认证命令**:
```bash
# 更新前
my-cli get-users --auth-token "your-bearer-token"

# 更新后
my-cli --auth-token "your-bearer-token" --output json get-users
```

## 📋 参数顺序规则

### 三类参数

| 参数类型 | 示例 | 位置 | 说明 |
|---------|------|------|------|
| **全局参数** | `--auth-token`, `--output` | 子命令**之前** | 应用于所有命令 |
| **子命令** | `create-chat-completion`, `get-users` | 全局参数**之后** | 要执行的操作 |
| **子命令参数** | `--raw-data`, `--userId` | 子命令**之后** | 特定于该子命令 |

### 正确格式

```bash
cli-name --global-param1 value1 --global-param2 value2 subcommand --subparam1 value1
```

### 常见错误

```bash
# ❌ 错误：全局参数放在子命令之后
my-cli subcommand --auth-token "xxx" --raw-data data.json

# ❌ 错误：使用短选项在错误位置
my-cli subcommand -o pretty --raw-data data.json

# ✅ 正确
my-cli --auth-token "xxx" --output pretty subcommand --raw-data data.json
```

## 🎯 Windows 特殊处理

### 引号问题

在 Windows 命令行中，JSON 字符串的嵌套引号可能导致问题。

**推荐解决方案**:

1. **使用 JSON 文件**
   ```bash
   # 创建请求文件
   cat > request.json << EOF
   {"model": "qwen-max", "messages": [{"role": "user", "content": "你好"}]}
   EOF

   # 使用文件路径
   my-cli --auth-token "sk-xxx" --output pretty subcommand --raw-data request.json
   ```

2. **使用配置文件**
   ```bash
   # 创建配置文件
   mkdir -p ~/.config/my-cli
   cat > ~/.config/my-cli/config.json << EOF
   {"auth_token": "sk-xxx"}
   EOF

   # 调用时无需传递 token
   my-cli --output pretty subcommand --raw-data request.json
   ```

## ✅ 验证测试

### 测试命令

```bash
# 测试 1: 基本调用
dashscope-cli --auth-token "sk-xxx" --output pretty create-chat-completion --raw-data request.json

# 测试 2: 使用配置文件
dashscope-cli --output pretty create-chat-completion --raw-data request.json

# 测试 3: 多轮对话
dashscope-cli --output pretty create-chat-completion --raw-data chat.json
```

### 测试结果

✅ 所有命令使用正确的参数顺序
✅ 认证功能正常工作
✅ JSON 文件方式避免 Windows 引号问题

## 📚 相关文档

- **完整示例**: [docs/DASHSCOPE_AUTH_EXAMPLE.md](DASHSCOPE_AUTH_EXAMPLE.md)
- **验证报告**: [docs/DASHSCOPE_VERIFICATION_REPORT.md](DASHSCOPE_VERIFICATION_REPORT.md)
- **快速参考**: [docs/DASHSCOPE_QUICK_REFERENCE.md](DASHSCOPE_QUICK_REFERENCE.md)

## 🔄 迁移指南

如果你有使用旧格式编写的脚本：

### 旧格式
```bash
my-cli subcommand --auth-token "xxx" --raw-data data.json -o pretty
```

### 新格式
```bash
my-cli --auth-token "xxx" --output pretty subcommand --raw-data data.json
```

**迁移步骤**:
1. 将 `--auth-token`, `--output` 等全局参数移到子命令之前
2. 将 `-o` 改为 `--output`
3. 考虑使用 JSON 文件代替内联 JSON
4. 测试命令是否正常工作

## 📊 更新统计

- **新增章节**: 1 个（"重要：命令参数顺序"）
- **更新示例**: 15+ 处
- **修复命令**: 20+ 个
- **新增说明**: Windows 引号处理、参数顺序规则

---

**更新完成时间**: 2025-04-27
**影响范围**: 所有 CLI 调用示例
**向后兼容性**: 否，需要更新现有脚本使用新的参数顺序
