"""Tests for spec model."""

import pytest

from cli4agent.model.command import Command, Parameter
from cli4agent.model.spec import APISpec


class TestAPISpec:
    """Tests for APISpec."""

    def test_create_spec(self):
        spec = APISpec(
            name="test-cli",
            description="Test CLI",
            base_url="https://api.example.com",
            source_type="openapi",
        )
        assert spec.name == "test-cli"
        assert spec.description == "Test CLI"
        assert spec.base_url == "https://api.example.com"
        assert spec.source_type == "openapi"
        assert len(spec.commands) == 0

    def test_with_commands(self):
        commands = [
            Command(
                name="get-user",
                description="Get user",
                group="users",
            ),
            Command(
                name="list-users",
                description="List users",
                group="users",
            ),
            Command(
                name="get-pet",
                description="Get pet",
                group="pets",
            ),
        ]
        spec = APISpec(
            name="test-cli",
            description="Test CLI",
            base_url="https://api.example.com",
            source_type="openapi",
            commands=commands,
        )

        assert len(spec.commands) == 3
        assert len(spec.get_groups()) == 2
        assert "users" in spec.get_groups()
        assert "pets" in spec.get_groups()

    def test_get_commands_by_group(self):
        commands = [
            Command(
                name="get-user",
                description="Get user",
                group="users",
            ),
            Command(
                name="list-users",
                description="List users",
                group="users",
            ),
            Command(
                name="get-pet",
                description="Get pet",
                group="pets",
            ),
        ]
        spec = APISpec(
            name="test-cli",
            description="Test CLI",
            base_url="https://api.example.com",
            source_type="openapi",
            commands=commands,
        )

        users_cmds = spec.get_commands_by_group("users")
        assert len(users_cmds) == 2

        pets_cmds = spec.get_commands_by_group("pets")
        assert len(pets_cmds) == 1

    def test_get_command(self):
        commands = [
            Command(
                name="get-user",
                description="Get user",
            ),
            Command(
                name="list-users",
                description="List users",
            ),
        ]
        spec = APISpec(
            name="test-cli",
            description="Test CLI",
            base_url="https://api.example.com",
            source_type="openapi",
            commands=commands,
        )

        cmd = spec.get_command("get-user")
        assert cmd is not None
        assert cmd.name == "get-user"

        cmd = spec.get_command("not-found")
        assert cmd is None

    def test_get_groups(self):
        commands = [
            Command(name="a", description="A", group="users"),
            Command(name="b", description="B", group="pets"),
            Command(name="c", description="C", group=None),
            Command(name="d", description="D", group="users"),
        ]
        spec = APISpec(
            name="test-cli",
            description="Test CLI",
            base_url="https://api.example.com",
            source_type="openapi",
            commands=commands,
        )

        groups = spec.get_groups()
        assert groups == ["pets", "users"]  # Sorted
