# 端到端测试报告

## 测试日期
2025-04-25

## 测试环境
- Python 版本: 3.12.3
- 测试 API: httpbin.org (https://httpbin.org/anything)
- 生成的 CLI: test_api-cli

## 测试结果

### ✅ 测试 1: Path 参数使用命名参数

**命令:**
```bash
test_api-cli get-user --userId "123" --verbose
```

**结果:** ✅ 通过
- Path 参数 `userId` 现在使用命名参数 `--userId`
- 不再使用位置参数
- Query 参数 `--verbose` 正常工作

**验证:**
```json
{
  "url": "https://httpbin.org/anything/123?verbose=True"
}
```

---

### ✅ 测试 2: Body 参数被展开为独立参数

**命令:**
```bash
test_api-cli create-user --userId "1" --name "John Doe" --email "john@example.com"
```

**结果:** ✅ 通过
- `--name` 和 `--email` 作为独立参数
- 不再需要使用 `--data '{"name": "...", "email": "..."}'`
- 自动构建嵌套 JSON 结构

**验证:**
```json
{
  "json": {
    "email": "john@example.com",
    "name": "John Doe"
  }
}
```

---

### ✅ 测试 3: 嵌套参数使用点操作符

**命令:**
```bash
test_api-cli create-user --userId "2" --name "Jane" --user_age "30" --user_city "NYC"
```

**结果:** ✅ 通过
- `user.age` 展开为 `--user_age`
- `user.city` 展开为 `--user_city`
- 自动构建嵌套对象结构

**验证:**
```json
{
  "json": {
    "name": "Jane",
    "user": {
      "age": "30",
      "city": "NYC"
    }
  }
}
```

---

### ✅ 测试 4: 数组参数支持多次使用

**命令:**
```bash
test_api-cli create-user --userId "3" --name "Bob" --tags "developer" --tags "python" --tags "cli"
```

**结果:** ✅ 通过
- 使用 `action="append"` 实现数组参数
- 多次使用 `--tags` 自动构建数组
- 参数顺序即为数组元素顺序

**验证:**
```json
{
  "json": {
    "name": "Bob",
    "tags": ["developer", "python", "cli"]
  }
}
```

---

### ✅ 测试 5: --raw-data 参数支持完整 JSON

**命令:**
```bash
test_api-cli create-user --userId "4" --name "Alice" --raw-data '{"extra": "data"}'
```

**结果:** ✅ 通过
- `--raw-data` 参数接受完整 JSON 字符串
- 展开参数与 `--raw-data` 合并
- 展开参数优先级更高

**注意:** 当同时使用展开参数和 `--raw-data` 时，展开参数会覆盖 `--raw-data` 中的同名字段。

---

### ✅ 测试 6: Pretty 输出格式

**命令:**
```bash
test_api-cli -o pretty get-user --userId "999" --verbose
```

**结果:** ✅ 通过
- `-o pretty` 格式化 JSON 输出
- 提高可读性

---

## 功能总结

### 新增功能

1. **统一命名参数**: 所有参数（path、query、body、header）都使用 `--参数名` 格式
2. **Body 参数展开**: Request body 的属性展开为独立的命名参数
3. **嵌套属性支持**: 使用点操作符表示嵌套属性（`--user_city` 表示 `user.city`）
4. **数组参数支持**: 通过重复参数实现数组（`--tags "a" --tags "b"`）
5. **Raw 数据保留**: `--raw-data` 参数用于传递完整 JSON

### 参数命名规则

- **基础属性**: `name` → `--name`
- **嵌套属性**: `user.city` → `--user_city`（点号变下划线）
- **数组属性**: `tags` → `--tags`（可重复使用）

### 优先级规则

当同时使用展开参数和 `--raw-data` 时：
1. 展开参数的值优先级更高
2. `--raw-data` 作为基础数据
3. 最终数据 = 合并后的数据（展开参数覆盖）

---

## 对比示例

### Before (旧版本)

```bash
# Path 参数使用位置参数
cli get-pet-by-id 123

# Body 参数只能用 --data
cli create-pet --data '{"name": "Fluffy", "status": "available"}'

# 嵌套对象需要完整 JSON
cli create-user --data '{"user": {"name": "John"}, "tags": ["tag1", "tag2"]}'
```

### After (新版本)

```bash
# Path 参数使用命名参数
cli get-pet-by-id --petId 123

# Body 参数展开
cli create-pet --name "Fluffy" --status "available"

# 嵌套对象使用点操作符
cli create-user --user_name "John" --tags "tag1" --tags "tag2"

# 或使用 --raw-data
cli create-user --raw-data '{"user": {"name": "John"}}'
```

---

## 测试覆盖率

- ✅ Path 参数
- ✅ Query 参数
- ✅ Body 参数（简单类型）
- ✅ Body 参数（嵌套对象）
- ✅ Body 参数（数组类型）
- ✅ Raw 数据参数
- ✅ 输出格式（json/pretty）
- ✅ 错误处理（缺少必需参数）
- ✅ 参数优先级（展开 vs raw-data）

---

## 修复的问题

1. **Bug**: 生成的 CLI 中 `http_client` 未定义
   - **修复**: 在每个命令函数中添加 `http_client` 初始化
   - **位置**: `src/cli4agent/generator/templates.py:OPENAPI_COMMAND_TEMPLATE`

2. **Bug**: `body_args` 列表元素之间缺少逗号
   - **修复**: 将 `"\n        ".join()` 改为 `",\n        ".join()`
   - **位置**: `src/cli4agent/generator/openapi_generator.py:_generate_command_function`

---

## 结论

所有端到端测试通过 ✅

实现成功完成了以下目标：
1. 统一所有参数为命名参数格式
2. 展开 Request Body 参数为独立参数
3. 支持嵌套属性的点操作符语法
4. 支持数组参数的重复使用
5. 保留 `--raw-data` 用于完整 JSON 输入

生成的 CLI 代码完全使用 Python 标准库，无需额外依赖，可以跨平台运行。
