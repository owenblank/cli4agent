"""Tests for command model."""

import pytest

from cli4agent.model.command import Command, Parameter


class TestParameter:
    """Tests for Parameter."""

    def test_create_parameter(self):
        param = Parameter(
            name="userId",
            type="int",
            json_type="integer",
            required=True,
            description="User ID",
        )
        assert param.name == "userId"
        assert param.type == "int"
        assert param.json_type == "integer"
        assert param.required is True


class TestCommand:
    """Tests for Command."""

    def test_create_command(self):
        cmd = Command(
            name="get-user",
            description="Get user by ID",
        )
        assert cmd.name == "get-user"
        assert cmd.description == "Get user by ID"

    def test_with_parameters(self):
        params = [
            Parameter(
                name="userId",
                type="int",
                json_type="integer",
                required=True,
                param_type="path",
            ),
            Parameter(
                name="verbose",
                type="bool",
                json_type="boolean",
                required=False,
                param_type="query",
            ),
        ]
        cmd = Command(
            name="get-user",
            description="Get user by ID",
            parameters=params,
        )

        assert len(cmd.parameters) == 2
        assert len(cmd.get_required_params()) == 1
        assert len(cmd.get_optional_params()) == 1
        assert len(cmd.get_path_params()) == 1
        assert len(cmd.get_query_params()) == 1

    def test_get_required_params(self):
        params = [
            Parameter(
                name="a",
                type="str",
                json_type="string",
                required=True,
            ),
            Parameter(
                name="b",
                type="str",
                json_type="string",
                required=False,
            ),
        ]
        cmd = Command(name="test", description="Test", parameters=params)

        required = cmd.get_required_params()
        assert len(required) == 1
        assert required[0].name == "a"

    def test_get_optional_params(self):
        params = [
            Parameter(
                name="a",
                type="str",
                json_type="string",
                required=True,
            ),
            Parameter(
                name="b",
                type="str",
                json_type="string",
                required=False,
            ),
        ]
        cmd = Command(name="test", description="Test", parameters=params)

        optional = cmd.get_optional_params()
        assert len(optional) == 1
        assert optional[0].name == "b"

    def test_get_path_params(self):
        params = [
            Parameter(
                name="userId",
                type="int",
                json_type="integer",
                required=True,
                param_type="path",
            ),
            Parameter(
                name="verbose",
                type="bool",
                json_type="boolean",
                required=False,
                param_type="query",
            ),
        ]
        cmd = Command(name="test", description="Test", parameters=params)

        path_params = cmd.get_path_params()
        assert len(path_params) == 1
        assert path_params[0].name == "userId"

    def test_get_query_params(self):
        params = [
            Parameter(
                name="userId",
                type="int",
                json_type="integer",
                required=True,
                param_type="path",
            ),
            Parameter(
                name="verbose",
                type="bool",
                json_type="boolean",
                required=False,
                param_type="query",
            ),
        ]
        cmd = Command(name="test", description="Test", parameters=params)

        query_params = cmd.get_query_params()
        assert len(query_params) == 1
        assert query_params[0].name == "verbose"
