"""Tests for OpenAPI parser."""

import pytest

from cli4agent.openapi.parser import _expand_schema_properties


class TestExpandSchemaProperties:
    """Test schema property expansion."""

    def test_expand_simple_properties(self):
        """Test expanding simple object properties."""
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
                "email": {"type": "string"},
            },
            "required": ["name"],
        }

        result = _expand_schema_properties(schema)

        assert len(result) == 3
        assert result[0]["name"] == "name"
        assert result[0]["json_path"] == "name"
        assert result[0]["required"] is True
        assert result[0]["is_array"] is False

        assert result[1]["name"] == "age"
        assert result[1]["required"] is False

        assert result[2]["name"] == "email"
        assert result[2]["required"] is False

    def test_expand_nested_properties(self):
        """Test expanding nested object properties."""
        schema = {
            "type": "object",
            "properties": {
                "user": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "email": {"type": "string"},
                    },
                    "required": ["name"],
                },
                "address": {
                    "type": "object",
                    "properties": {
                        "street": {"type": "string"},
                        "city": {"type": "string"},
                    },
                },
            },
        }

        result = _expand_schema_properties(schema)

        # Should flatten to 4 properties
        assert len(result) == 4

        # Check user.name
        user_name = next(p for p in result if p["json_path"] == "user.name")
        assert user_name["name"] == "user.name"
        assert user_name["required"] is True

        # Check user.email
        user_email = next(p for p in result if p["json_path"] == "user.email")
        assert user_email["name"] == "user.email"
        assert user_email["required"] is False

        # Check address.street
        address_street = next(p for p in result if p["json_path"] == "address.street")
        assert address_street["name"] == "address.street"
        assert address_street["required"] is False

        # Check address.city
        address_city = next(p for p in result if p["json_path"] == "address.city")
        assert address_city["name"] == "address.city"
        assert address_city["required"] is False

    def test_expand_array_properties(self):
        """Test expanding array properties."""
        schema = {
            "type": "object",
            "properties": {
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "scores": {
                    "type": "array",
                    "items": {"type": "integer"},
                },
            },
        }

        result = _expand_schema_properties(schema)

        assert len(result) == 2
        assert result[0]["name"] == "tags"
        assert result[0]["json_path"] == "tags"
        assert result[0]["is_array"] is True

        assert result[1]["name"] == "scores"
        assert result[1]["json_path"] == "scores"
        assert result[1]["is_array"] is True

    def test_expand_deeply_nested_properties(self):
        """Test expanding deeply nested object properties."""
        schema = {
            "type": "object",
            "properties": {
                "level1": {
                    "type": "object",
                    "properties": {
                        "level2": {
                            "type": "object",
                            "properties": {
                                "value": {"type": "string"},
                            },
                        },
                    },
                },
            },
        }

        result = _expand_schema_properties(schema)

        assert len(result) == 1
        assert result[0]["json_path"] == "level1.level2.value"
        assert result[0]["name"] == "level1.level2.value"

    def test_expand_mixed_properties(self):
        """Test expanding mixed simple and nested properties."""
        schema = {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "user": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                    },
                },
                "tags": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": ["id"],
        }

        result = _expand_schema_properties(schema)

        assert len(result) == 3

        # Check simple property
        id_prop = next(p for p in result if p["json_path"] == "id")
        assert id_prop["required"] is True
        assert id_prop["is_array"] is False

        # Check nested property
        user_name = next(p for p in result if p["json_path"] == "user.name")
        assert user_name["required"] is False
        assert user_name["is_array"] is False

        # Check array property
        tags = next(p for p in result if p["json_path"] == "tags")
        assert tags["required"] is False
        assert tags["is_array"] is True

    def test_expand_empty_properties(self):
        """Test expanding schema with no properties."""
        schema = {
            "type": "object",
            "properties": {},
        }

        result = _expand_schema_properties(schema)

        assert len(result) == 0

    def test_expand_with_prefix(self):
        """Test expanding with a prefix."""
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "integer"},
            },
        }

        result = _expand_schema_properties(schema, prefix="user")

        assert len(result) == 2
        assert result[0]["json_path"] == "user.name"
        assert result[1]["json_path"] == "user.age"


class TestParameterConflictDetection:
    """Test parameter name conflict detection in OpenAPI operations."""

    def test_path_and_body_parameter_conflict(self):
        """Test that path parameter and body parameter with same name are detected."""
        from cli4agent.openapi.parser import parse_openapi_dict
        from cli4agent.exceptions import ParseError

        spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "Test API",
                "version": "1.0.0"
            },
            "paths": {
                "/users/{name}": {
                    "put": {
                        "operationId": "update-user",
                        "parameters": [
                            {
                                "name": "name",
                                "in": "path",
                                "required": True,
                                "schema": {"type": "string"}
                            }
                        ],
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "name": {
                                                "type": "string",
                                                "description": "New name"
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        # Should raise ParseError due to parameter name conflict
        with pytest.raises(ParseError) as exc_info:
            parse_openapi_dict(spec)

        error_msg = str(exc_info.value)
        assert "Parameter name conflict" in error_msg
        assert "update-user" in error_msg
        assert "'name'" in error_msg
        assert "path parameter" in error_msg
        assert "request body property" in error_msg

    def test_no_conflict_unique_parameters(self):
        """Test that operations with unique parameter names parse successfully."""
        from cli4agent.openapi.parser import parse_openapi_dict

        spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "Test API",
                "version": "1.0.0"
            },
            "paths": {
                "/users/{id}": {
                    "get": {
                        "operationId": "get-user",
                        "parameters": [
                            {
                                "name": "id",
                                "in": "path",
                                "required": True,
                                "schema": {"type": "string"}
                            }
                        ]
                    }
                }
            }
        }

        # Should not raise any error
        api_spec = parse_openapi_dict(spec)
        assert api_spec is not None
        assert len(api_spec.commands) == 1

    def test_conflict_error_message_includes_fix_suggestions(self):
        """Test that conflict error message includes helpful fix suggestions."""
        from cli4agent.openapi.parser import parse_openapi_dict
        from cli4agent.exceptions import ParseError

        spec = {
            "openapi": "3.0.0",
            "info": {
                "title": "Test API",
                "version": "1.0.0"
            },
            "paths": {
                "/items/{item_id}": {
                    "patch": {
                        "operationId": "patch-item",
                        "parameters": [
                            {
                                "name": "item_id",
                                "in": "path",
                                "required": True,
                                "schema": {"type": "string"}
                            }
                        ],
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "item_id": {
                                                "type": "string"
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        with pytest.raises(ParseError) as exc_info:
            parse_openapi_dict(spec)

        error_msg = str(exc_info.value)
        # Check that error message includes fix suggestions
        assert "rename the placeholder" in error_msg or "rename" in error_msg
        assert "OpenAPI spec" in error_msg

