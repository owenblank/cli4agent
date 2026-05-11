# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

`cli4agent` 是一个用 Python 编写的 **CLI 生成工具**，旨在协助传统应用开发者将现有应用转换为可供 AI Agent 使用的 CLI 工具。它可以从以下来源生成独立的 CLI 脚本：
- Remote MCP (Model Context Protocol) 服务器 URL
- OpenAPI Schema 文件

通过将传统应用的 OpenAPI 或 MCP 接口转换为独立的 CLI 工具，开发者可以让 AI Agent 通过标准化的命令行界面调用应用功能，实现应用的智能化集成和自动化。

### 关键设计约束

**生成的 CLI 脚本必须只使用 Python 标准库**（无第三方依赖）。这确保了：
- 跨平台兼容性（Linux、macOS、Windows）
- 生成的脚本无需 `pip install`
- 无编译/平台特定依赖（无 Rust/C 扩展）

生成器工具本身可以使用依赖，但其**输出**必须是纯标准库。

## 项目结构（规划中）

```
cli4agent/
├── pyproject.toml          # 项目配置
├── .python-version         # Python 3.12
├── src/
│   └── cli4agent/
│       ├── __init__.py
│       ├── cli.py          # 生成器工具的主入口
│       ├── mcp/            # MCP 客户端和 schema 获取
│       ├── openapi/        # OpenAPI schema 解析
│       ├── generator/      # CLI 代码生成逻辑
│       └── templates/      # 生成脚本的模板
└── tests/
```

## 架构说明

- **输入层**: 处理 MCP 服务器通信或 OpenAPI 文件读取
- **Schema 标准化**: 将不同输入格式转换为统一的内部表示
- **代码生成器**: 生成使用 argparse + http.client/urllib 的 Python 脚本
- **模板引擎**: 可使用 string.Template（标准库）或 f-strings 进行代码生成

## 参考实现

设计参考 **OnlyCLI**（基于 Golang 的 CLI 生成器）。值得学习的关键模式：
- 如何从 schema 发现可用命令
- 如何将 API 端点映射到 CLI 子命令
- 如何处理参数映射和类型转换

## 开发命令

```bash
# 开发模式安装
uv pip install -e .

# 安装开发依赖（包括测试工具）
uv pip install -e ".[dev]"

# 运行 CLI 生成器
uv run cli4agent --mcp-url <url> --output script.py
uv run cli4agent --openapi schema.yaml --output script.py

# 运行完整测试套件（带覆盖率报告）
uv run pytest tests/ -v --tb=short --cov=src/cli4agent --cov-report=term-missing

# 运行测试（不带覆盖率）
uv run pytest tests/ -v

# 运行特定测试文件
uv run pytest tests/integration/test_e2e.py -v

# 运行特定测试用例
uv run pytest tests/integration/test_e2e.py::test_generate_cli_with_path_params -v

# 生成 HTML 覆盖率报告
uv run pytest tests/ --cov=src/cli4agent --cov-report=html

# 类型检查
uv run mypy src/

# 代码检查
uv run ruff check src/
```

## 生成脚本适用的标准库模块

生成 CLI 脚本时，优先使用：
- `argparse` - CLI 参数解析
- `http.client` 或 `urllib.request` - HTTP 请求
- `json` - JSON 处理
- `pathlib` - 文件路径
- `dataclasses` - 数据结构
- `typing` - 类型提示
- `sys`, `os`, `subprocess` - 系统操作

避免在生成输出中使用外部库如 `requests`、`click`、`typer`、`pydantic`。

## 编码处理

cli4agent 支持自动检测和处理多种文件编码，以确保最大兼容性：

### 支持的编码格式

- **UTF-8**（默认和推荐）
- **GBK/GB2312/GB18030**（中文编码）
- **Latin-1/ISO-8859-1**（西欧编码）
- **CP1252**（Windows 西欧编码）

### 自动编码检测

当读取以下文件时，cli4agent 会自动尝试多种编码：

1. **OpenAPI Spec 文件**（`src/cli4agent/openapi/parser.py`）
2. **配置文件**（生成的 CLI 中）
3. **JSON 数据文件**（通过 `--raw-data` 参数）

### 实现细节

**OpenAPI Parser:**
```python
# 自动尝试多种编码
encodings = ["utf-8", "gbk", "gb2312", "gb18030", "latin-1", "iso-8859-1", "cp1252"]
for encoding in encodings:
    try:
        content = file_path.read_text(encoding=encoding)
        break
    except UnicodeDecodeError:
        continue
```

**配置文件（生成的 CLI）:**
```python
# 生成的 CLI 也支持多编码读取
encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
for encoding in encodings:
    try:
        with open(config_path, "r", encoding=encoding) as f:
            config = json.load(f)
            break
    except (UnicodeDecodeError, json.JSONDecodeError):
        continue
```

### 最佳实践

1. **优先使用 UTF-8**：所有新文件应使用 UTF-8 编码保存
2. **明确指定编码**：在代码中显式指定 `encoding="utf-8"`
3. **优雅降级**：当 UTF-8 失败时，自动尝试其他编码
4. **友好的错误消息**：当所有编码都失败时，提供清晰的错误信息

### 测试编码支持

```bash
# 测试不同编码的 OpenAPI spec
# 1. UTF-8 编码（推荐）
cli4agent from-openapi --openapi spec-utf8.yaml --output my-cli

# 2. GBK 编码（自动检测）
cli4agent from-openapi --openapi spec-gbk.yaml --output my-cli

# 3. 如果自动检测失败，先转换编码
iconv -f GBK -t UTF-8 spec-gbk.yaml > spec-utf8.yaml
cli4agent from-openapi --openapi spec-utf8.yaml --output my-cli
```
