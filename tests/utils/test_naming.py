"""Tests for naming utilities."""

import pytest

from cli4agent.utils.naming import (
    make_class_name,
    make_command_name,
    make_function_name,
    make_valid_identifier,
    to_camel_case,
    to_kebab_case,
    to_pascal_case,
    to_snake_case,
)


class TestKebabCase:
    """Tests for to_kebab_case."""

    def test_camel_to_kebab(self):
        assert to_kebab_case("getUser") == "get-user"
        assert to_kebab_case("GetUserID") == "get-user-id"
        assert to_kebab_case("APIResponse") == "api-response"

    def test_snake_to_kebab(self):
        assert to_kebab_case("get_user") == "get-user"
        assert to_kebab_case("user_id") == "user-id"

    def test_pascal_to_kebab(self):
        assert to_kebab_case("GetUser") == "get-user"
        assert to_kebab_case("UserID") == "user-id"


class TestSnakeCase:
    """Tests for to_snake_case."""

    def test_camel_to_snake(self):
        assert to_snake_case("getUser") == "get_user"
        assert to_snake_case("GetUserID") == "get_user_id"
        assert to_snake_case("APIResponse") == "api_response"

    def test_kebab_to_snake(self):
        assert to_snake_case("get-user") == "get_user"
        assert to_snake_case("user-id") == "user_id"

    def test_chinese_to_pinyin(self):
        # 新增：中文转拼音测试
        assert to_snake_case("天气API") == "tian_qi_api"
        assert to_snake_case("公共查询") == "gong_gong_cha_xun"

    def test_mixed_chinese_english(self):
        # 新增：中英文混合测试
        assert to_snake_case("公共天气查询 OpenAPI") == "gong_gong_tian_qi_cha_xun_open_api"
        assert to_snake_case("用户API") == "yong_hu_api"

    def test_chinese_with_separators(self):
        # 新增：中文带分隔符测试
        assert to_snake_case("天气-查询") == "tian_qi_cha_xun"
        assert to_snake_case("用户_ID") == "yong_hu_id"


class TestCamelCase:
    """Tests for to_camel_case."""

    def test_snake_to_camel(self):
        assert to_camel_case("get_user") == "getUser"
        assert to_camel_case("user_id") == "userId"

    def test_kebab_to_camel(self):
        assert to_camel_case("get-user") == "getUser"
        assert to_camel_case("user-id") == "userId"


class TestPascalCase:
    """Tests for to_pascal_case."""

    def test_snake_to_pascal(self):
        assert to_pascal_case("get_user") == "GetUser"
        assert to_pascal_case("user_id") == "UserId"

    def test_camel_to_pascal(self):
        assert to_pascal_case("getUser") == "GetUser"
        assert to_pascal_case("userID") == "UserID"


class TestValidIdentifier:
    """Tests for make_valid_identifier."""

    def test_basic(self):
        assert make_valid_identifier("get_user") == "get_user"
        assert make_valid_identifier("getUser") == "getUser"

    def test_special_chars(self):
        assert make_valid_identifier("get-user") == "get_user"
        assert make_valid_identifier("user@name") == "user_name"
        assert make_valid_identifier("user.name") == "user_name"

    def test_starting_number(self):
        assert make_valid_identifier("123abc") == "_123abc"
        assert make_valid_identifier("1user") == "_1user"

    def test_empty(self):
        assert make_valid_identifier("") == "_"


class TestCommandName:
    """Tests for make_command_name."""

    def test_basic(self):
        assert make_command_name("getUser") == "get-user"
        assert make_command_name("get_user") == "get-user"
        assert make_command_name("GetUser") == "get-user"


class TestFunctionName:
    """Tests for make_function_name."""

    def test_basic(self):
        assert make_function_name("getUser") == "get_user"
        assert make_function_name("get-user") == "get_user"
        assert make_function_name("GetUser") == "get_user"


class TestClassName:
    """Tests for make_class_name."""

    def test_basic(self):
        assert make_class_name("get_user") == "GetUser"
        assert make_class_name("get-user") == "GetUser"
        assert make_class_name("getUser") == "GetUser"
