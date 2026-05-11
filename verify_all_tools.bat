@echo off
echo ==========================================
 echo   test-cli-new 完整验证脚本
 echo ==========================================
 echo.

 echo [基础功能验证]
 echo.
 echo 1. 查看帮助信息:
 test-cli-new --help
 echo.

 echo [工具验证]
 echo.
 echo 工具 1: calculate - 数学计算
 echo ------------------------------
 echo 基础计算:
 test-cli-new --output pretty calculate --expression "1 + 1"
 echo.
 echo 复杂运算:
 test-cli-new --output pretty calculate --expression "100 + 250"
 test-cli-new --output pretty calculate --expression "50 * 3"
 echo.
 echo 工具 2: reverse-text - 文本反转
 echo ----------------------------------
 echo 英文反转:
 test-cli-new --output pretty reverse-text --text "Hello World"
 echo.
 echo 中文反转:
 test-cli-new --output pretty reverse-text --text "你好世界"
 echo.
 echo 工具 3: get-current-time - 获取时间
 echo -------------------------------------
 echo 默认格式:
 test-cli-new --output pretty get-current-time
 echo.
 echo 可读格式:
 test-cli-new --output pretty get-current-time --format readable
 echo.
 echo 工具 4: echo-json - JSON 回显
 echo ------------------------------
 echo 基础回显:
 test-cli-new --output pretty echo-json --data "Hello" --repeat 2
 echo.
 echo 中文回显:
 test-cli-new --output pretty echo-json --data "测试" --repeat 3
 echo.

 echo [认证验证]
 echo.
 echo 有效 session 测试:
 test-cli-new --output pretty calculate --expression "999 + 1"
 echo.

 echo ==========================================
 echo   验证完成
 echo ==========================================
 pause