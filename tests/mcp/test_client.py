"""Tests for MCP client."""

import json
from unittest import mock

import pytest

from cli4agent.exceptions import MCPServerError
from cli4agent.mcp.client import MCPClient, MCPResponse


class TestMCPResponse:
    """Test MCPResponse dataclass."""

    def test_success_response(self):
        """Test successful response."""
        response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={"status": "ok"},
            error=None,
        )

        assert response.is_success is True
        assert response.has_result is True
        assert response.result == {"status": "ok"}

    def test_error_response(self):
        """Test error response."""
        response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result=None,
            error={"code": -32000, "message": "Server error"},
        )

        assert response.is_success is False
        assert response.has_result is False
        assert response.error["code"] == -32000

    def test_response_with_no_result(self):
        """Test response with no result."""
        response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result=None,
            error=None,
        )

        assert response.is_success is True
        assert response.has_result is False


class TestMCPServerError:
    """Test MCPServerError exception."""

    def test_error_creation(self):
        """Test creating error exception."""
        error = MCPServerError("Test error", code=-32001, data={"key": "value"})

        assert str(error) == "Test error"
        assert error.message == "Test error"
        assert error.code == -32001
        assert error.data == {"key": "value"}

    def test_error_with_defaults(self):
        """Test error with default values."""
        error = MCPServerError("Test error")

        assert error.code == -32000
        assert error.data is None


class TestMCPClient:
    """Test MCPClient."""

    def test_init_http(self):
        """Test initializing HTTP client."""
        client = MCPClient("http://example.com/mcp")

        assert client.server_url == "http://example.com/mcp"
        assert client.timeout == 30
        assert client._is_sse is False
        assert client._message_endpoint is None

    def test_init_https(self):
        """Test initializing HTTPS client."""
        client = MCPClient("https://example.com/mcp")

        assert client._is_sse is False

    def test_init_sse(self):
        """Test initializing SSE client."""
        client = MCPClient("https://example.com/mcp/sse")

        assert client.server_url == "https://example.com/mcp/sse"
        assert client._is_sse is True

    def test_init_sse_trailing_slash(self):
        """Test initializing SSE client with trailing slash."""
        client = MCPClient("https://example.com/sse/")

        assert client._is_sse is True

    def test_init_custom_timeout(self):
        """Test initializing with custom timeout."""
        client = MCPClient("http://example.com/mcp", timeout=60)

        assert client.timeout == 60

    def test_get_next_id(self):
        """Test request ID generation."""
        client = MCPClient("http://example.com/mcp")

        id1 = client._get_next_id()
        id2 = client._get_next_id()
        id3 = client._get_next_id()

        assert id1 == 1
        assert id2 == 2
        assert id3 == 3

    def test_make_request_without_params(self):
        """Test making request without parameters."""
        client = MCPClient("http://example.com/mcp")

        request = client._make_request("test_method")

        assert request["jsonrpc"] == "2.0"
        assert request["method"] == "test_method"
        assert request["id"] == 1
        assert "params" not in request

    def test_make_request_with_params(self):
        """Test making request with parameters."""
        client = MCPClient("http://example.com/mcp")

        request = client._make_request("test_method", {"key": "value"})

        assert request["jsonrpc"] == "2.0"
        assert request["method"] == "test_method"
        assert request["params"] == {"key": "value"}

    def test_send_http_success(self):
        """Test successful HTTP request."""
        client = MCPClient("http://example.com/mcp")

        mock_response = mock.Mock()
        mock_response.read.return_value = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"status": "ok"}
        }).encode("utf-8")

        # Add __enter__ and __exit__ methods for context manager
        mock_response.__enter__ = mock.Mock(return_value=mock_response)
        mock_response.__exit__ = mock.Mock(return_value=False)

        with mock.patch("urllib.request.urlopen", return_value=mock_response) as mock_urlopen:
            response = client._send_http({"jsonrpc": "2.0", "id": 1, "method": "test"})

            assert response.is_success is True
            assert response.result == {"status": "ok"}
            mock_urlopen.assert_called_once()

    def test_send_http_error(self):
        """Test HTTP error response."""
        client = MCPClient("http://example.com/mcp")

        # Use urllib.error.HTTPError instead of Mock
        import urllib.error
        error_response = urllib.error.HTTPError(
            url="http://example.com/mcp",
            code=500,
            msg="Internal Server Error",
            hdrs={},
            fp=None
        )

        with mock.patch("urllib.request.urlopen", side_effect=error_response):
            response = client._send_http({"jsonrpc": "2.0", "id": 1, "method": "test"})

            assert response.is_success is False
            # HTTPError should be caught and wrapped
            assert response.error["code"] == 500

    def test_send_http_connection_error(self):
        """Test HTTP connection error."""
        client = MCPClient("http://example.com/mcp")

        with mock.patch("urllib.request.urlopen", side_effect=Exception("Connection failed")):
            response = client._send_http({"jsonrpc": "2.0", "id": 1, "method": "test"})

            assert response.is_success is False
            assert response.error["code"] == -32000

    def test_send_uses_http_for_non_sse(self):
        """Test that HTTP transport is used for non-SSE URLs."""
        client = MCPClient("http://example.com/mcp")

        mock_response = mock.Mock()
        mock_response.read.return_value = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "result": {"status": "ok"}
        }).encode("utf-8")
        mock_response.__enter__ = mock.Mock(return_value=mock_response)
        mock_response.__exit__ = mock.Mock(return_value=False)

        with mock.patch("urllib.request.urlopen", return_value=mock_response):
            response = client._send("test_method")

            assert response.is_success is True

    def test_parse_sse_events(self):
        """Test parsing SSE event data."""
        client = MCPClient("http://example.com/mcp")

        sse_data = "event: endpoint\ndata: /docs/message?sessionId=123\n\n"
        events = client._parse_sse_events(sse_data)

        assert len(events) == 1
        assert events[0] == ("endpoint", "/docs/message?sessionId=123")

    def test_parse_sse_events_multiple(self):
        """Test parsing multiple SSE events."""
        client = MCPClient("http://example.com/mcp")

        sse_data = "event: endpoint\ndata: /docs/message?sessionId=123\n\nevent: message\ndata: {\"jsonrpc\":\"2.0\",\"id\":1}\n\n"
        events = client._parse_sse_events(sse_data)

        assert len(events) == 2
        assert events[0] == ("endpoint", "/docs/message?sessionId=123")
        assert events[1] == ("message", '{"jsonrpc":"2.0","id":1}')

    def test_resolve_endpoint_url(self):
        """Test resolving SSE endpoint URL."""
        client = MCPClient("https://gitmcp.io/docs/sse")

        endpoint = client._resolve_endpoint_url("/*/message?sessionId=123")

        assert endpoint == "https://gitmcp.io/docs/message?sessionId=123"

    def test_require_success_with_success(self):
        """Test _require_success with successful response."""
        client = MCPClient("http://example.com/mcp")
        response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={"data": "test"},
            error=None,
        )

        result = client._require_success(response)
        assert result == {"data": "test"}

    def test_require_success_with_error(self):
        """Test _require_success with error response."""
        client = MCPClient("http://example.com/mcp")
        response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result=None,
            error={"code": -32000, "message": "Test error"},
        )

        with pytest.raises(MCPServerError) as exc_info:
            client._require_success(response)

        assert "Test error" in str(exc_info.value)
        assert exc_info.value.code == -32000

    def test_initialize(self):
        """Test initialize method."""
        client = MCPClient("http://example.com/mcp")

        mock_response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "Test Server", "version": "1.0.0"},
                "capabilities": {"tools": True},
            },
            error=None,
        )

        with mock.patch.object(client, "_send", return_value=mock_response):
            result = client.initialize()

            assert result["serverInfo"]["name"] == "Test Server"
            assert result["capabilities"]["tools"] is True

    def test_list_tools(self):
        """Test list_tools method."""
        client = MCPClient("http://example.com/mcp")

        mock_response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={
                "tools": [
                    {"name": "tool1", "description": "First tool"},
                    {"name": "tool2", "description": "Second tool"},
                ]
            },
            error=None,
        )

        with mock.patch.object(client, "_send", return_value=mock_response):
            tools = client.list_tools()

            assert len(tools) == 2
            assert tools[0]["name"] == "tool1"
            assert tools[1]["name"] == "tool2"

    def test_call_tool(self):
        """Test call_tool method."""
        client = MCPClient("http://example.com/mcp")

        mock_response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={"output": "test result"},
            error=None,
        )

        with mock.patch.object(client, "_send", return_value=mock_response):
            result = client.call_tool("test_tool", {"arg1": "value1"})

            assert result == {"output": "test result"}

    def test_list_resources(self):
        """Test list_resources method."""
        client = MCPClient("http://example.com/mcp")

        mock_response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={
                "resources": [
                    {"uri": "file:///test.txt", "name": "Test File"},
                ]
            },
            error=None,
        )

        with mock.patch.object(client, "_send", return_value=mock_response):
            resources = client.list_resources()

            assert len(resources) == 1
            assert resources[0]["uri"] == "file:///test.txt"

    def test_read_resource(self):
        """Test read_resource method."""
        client = MCPClient("http://example.com/mcp")

        mock_response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={"contents": [{"type": "text", "text": "content"}]},
            error=None,
        )

        with mock.patch.object(client, "_send", return_value=mock_response):
            result = client.read_resource("file:///test.txt")

            assert result["contents"][0]["text"] == "content"

    def test_list_prompts(self):
        """Test list_prompts method."""
        client = MCPClient("http://example.com/mcp")

        mock_response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={
                "prompts": [
                    {"name": "prompt1", "description": "First prompt"},
                ]
            },
            error=None,
        )

        with mock.patch.object(client, "_send", return_value=mock_response):
            prompts = client.list_prompts()

            assert len(prompts) == 1
            assert prompts[0]["name"] == "prompt1"

    def test_get_prompt(self):
        """Test get_prompt method."""
        client = MCPClient("http://example.com/mcp")

        mock_response = MCPResponse(
            jsonrpc="2.0",
            id=1,
            result={
                "messages": [{"role": "user", "content": {"type": "text", "text": "Hello"}}]
            },
            error=None,
        )

        with mock.patch.object(client, "_send", return_value=mock_response):
            result = client.get_prompt("test_prompt", {"arg": "value"})

            assert result["messages"][0]["content"]["text"] == "Hello"

    def test_close_http(self):
        """Test closing HTTP connection (no-op)."""
        client = MCPClient("http://example.com/mcp")

        # Should not raise any exception
        client.close()

    def test_close_sse(self):
        """Test closing SSE connection."""
        client = MCPClient("https://example.com/mcp/sse")

        # Simulate SSE state
        client._message_endpoint = "https://example.com/message"
        client._response_events[1] = mock.Mock()
        client._responses[1] = {"test": "data"}

        # Close should clear all SSE state
        client.close()

        assert client._message_endpoint is None
        assert client._response_events == {}
        assert client._responses == {}

    def test_context_manager(self):
        """Test using client as context manager."""
        client = MCPClient("http://example.com/mcp")

        with MCPClient("http://example.com/mcp") as c:
            assert c is not None

        # Should not raise any exception
        client.close()
