# Cookie Authentication Support

cli4agent现在支持基于Cookie的认证方式，可以通过在HTTP header中发送`Cookie: sessionId=xxxx`来进行身份验证。

## 在OpenAPI规范中定义Cookie认证

### 方法1: 使用`apiKey`类型与`cookie`位置

```yaml
openapi: 3.0.0
info:
  title: My API
  version: 1.0.0
components:
  securitySchemes:
    cookieAuth:
      type: apiKey
      in: cookie
      name: sessionId
security:
  - cookieAuth: []
paths:
  /users:
    get:
      summary: Get users
      responses:
        '200':
          description: Success
```

### 方法2: 使用命名包含"cookie"的方案

```yaml
components:
  securitySchemes:
    myCookieAuth:  # 名称包含"cookie"
      type: apiKey
      in: header
      name: Cookie
```

## 生成的CLI使用方法

当cli4agent检测到Cookie认证时，生成的CLI将包含`--session-id`参数：

```bash
# 使用生成的CLI
my-api-cli --session-id "your-session-id-here" get-users

# 或通过配置文件设置
my-api-cli config set auth_token "your-session-id-here"
my-api-cli get-users
```

## HTTP请求头格式

生成的CLI会在所有HTTP请求中添加以下header：

```
Cookie: sessionId=your-session-id-here
```

## 实现细节

Cookie认证会在以下位置被识别：

1. OpenAPI规范中`type: apiKey`且`in: cookie`的security scheme
2. security scheme名称包含"cookie"（不区分大小写）
3. security scheme的`name`字段为"cookie"

## 示例

完整的OpenAPI规范示例：

```yaml
openapi: 3.0.0
info:
  title: E-Commerce API
  version: 1.0.0
  description: API with cookie-based authentication
servers:
  - url: https://api.example.com
components:
  securitySchemes:
    cookieAuth:
      type: apiKey
      in: cookie
      description: Session ID for authentication
      name: sessionId
security:
  - cookieAuth: []
paths:
  /products:
    get:
      operationId: listProducts
      summary: List all products
      responses:
        '200':
          description: Successful response
          content:
            application/json:
              schema:
                type: array
                items:
                  type: object
                  properties:
                    id:
                      type: integer
                    name:
                      type: string
```

生成CLI：

```bash
cli4agent from-openapi --openapi api-spec.yaml --output my-api
cd my-api
pip install -e .
```

使用CLI：

```bash
# 列出产品（需要session ID）
my-api-cli --session-id "abc123def456" list-products
```

## 其他认证类型

cli4agent还支持以下认证类型：

- **Bearer Token**: `Authorization: Bearer <token>`
- **Basic Auth**: `Authorization: Basic <credentials>`
- **API Key**: 自定义header或查询参数（如`X-API-Key: <key>`）
