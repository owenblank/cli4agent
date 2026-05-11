"""Tests for utility functions."""

import pytest

from cli4agent.generator.utils import build_nested_data


class TestBuildNestedData:
    """Test build_nested_data function."""

    def test_simple_properties(self):
        """Test building nested data from simple properties."""
        body_params = [
            ("name", "John"),
            ("age", 30),
            ("email", "john@example.com"),
        ]

        result = build_nested_data(body_params)

        assert result == {
            "name": "John",
            "age": 30,
            "email": "john@example.com",
        }

    def test_nested_properties(self):
        """Test building nested data from nested properties."""
        body_params = [
            ("user.name", "John"),
            ("user.email", "john@example.com"),
            ("address.street", "123 Main St"),
            ("address.city", "NYC"),
        ]

        result = build_nested_data(body_params)

        assert result == {
            "user": {
                "name": "John",
                "email": "john@example.com",
            },
            "address": {
                "street": "123 Main St",
                "city": "NYC",
            },
        }

    def test_deeply_nested_properties(self):
        """Test building deeply nested data."""
        body_params = [
            ("level1.level2.value", "deep"),
        ]

        result = build_nested_data(body_params)

        assert result == {
            "level1": {
                "level2": {
                    "value": "deep",
                },
            },
        }

    def test_array_properties(self):
        """Test building data with array properties."""
        body_params = [
            ("tags", ["tag1", "tag2", "tag3"]),
            ("scores", [100, 200]),
        ]

        result = build_nested_data(body_params)

        assert result == {
            "tags": ["tag1", "tag2", "tag3"],
            "scores": [100, 200],
        }

    def test_none_values_ignored(self):
        """Test that None values are ignored."""
        body_params = [
            ("name", "John"),
            ("age", None),
            ("email", "john@example.com"),
        ]

        result = build_nested_data(body_params)

        assert result == {
            "name": "John",
            "email": "john@example.com",
        }
        assert "age" not in result

    def test_mixed_properties(self):
        """Test building data with mixed simple and nested properties."""
        body_params = [
            ("id", "123"),
            ("user.name", "John"),
            ("tags", ["tag1", "tag2"]),
        ]

        result = build_nested_data(body_params)

        assert result == {
            "id": "123",
            "user": {
                "name": "John",
            },
            "tags": ["tag1", "tag2"],
        }

    def test_empty_params(self):
        """Test building data with empty params."""
        body_params = []

        result = build_nested_data(body_params)

        assert result == {}

    def test_nested_array_extension(self):
        """Test extending existing arrays."""
        body_params = [
            ("tags", ["tag1", "tag2"]),
            ("tags", ["tag3"]),  # This extends the previous array
        ]

        result = build_nested_data(body_params)

        # Note: The current implementation extends the list
        assert result["tags"] == ["tag1", "tag2", "tag3"]
