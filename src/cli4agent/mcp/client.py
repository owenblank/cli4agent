"""MCP (Model Context Protocol) client implementation.

Implements JSON-RPC 2.0 communication with MCP servers over SSE or HTTP.
"""

import json
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any

from cli4agent.exceptions import MCPServerError

# SSE and HTTP transport only - WebSocket is not supported by MCP specification


@dataclass
class MCPResponse:
    """MCP JSON-RPC response."""

    jsonrpc: str
    id: int | str | None
    result: Any | None
    error: dict[str, Any] | None

    @property
    def is_success(self) -> bool:
        """Check if the response is successful."""
        return self.error is None

    @property
    def has_result(self) -> bool:
        """Check if the response has a result."""
        return self.result is not None


# Backward compatibility alias
MCPClientError = MCPServerError


class MCPClient:
    """MCP client for communicating with MCP servers.

    Supports SSE (Server-Sent Events) and HTTP (http://, https://) transports.
    Uses JSON-RPC 2.0 protocol.
    """

    def __init__(self, server_url: str, auth_type: str = "none", auth_token: str | None = None, timeout: int = 30, custom_headers: dict[str, str] | None = None):
        """Initialize MCP client.

        Args:
            server_url: MCP server URL (http://, https://, or SSE endpoint)
            auth_type: Authentication type (none, cookie, bearer, etc.)
            auth_token: Authentication token
            timeout: Request timeout in seconds
            custom_headers: Custom headers to include in requests (e.g., {"x-sign": "signature"})
        """
        self.server_url = server_url
        self.auth_type = auth_type
        self.auth_token = auth_token
        self.timeout = timeout
        self.custom_headers = custom_headers or {}
        self._request_id = 0
        # SSE transport attributes
        # Detect SSE: explicit /sse path, or gitmcp.io URLs which use SSE
        self._is_sse = (
            "/sse" in server_url or
            server_url.endswith("/sse") or
            "gitmcp.io" in server_url
        )
        self._sse_connection: Any | None = None  # Keep the SSE connection open
        self._message_endpoint: str | None = None
        self._sse_events: list[dict[str, Any]] = []
        self._sse_lock = threading.Lock()
        self._sse_thread: threading.Thread | None = None
        self._ready_event = threading.Event()
        self._response_events: dict[int, threading.Event] = {}
        self._responses: dict[int, dict[str, Any]] = {}

    def _get_next_id(self) -> int:
        """Get next request ID."""
        self._request_id += 1
        return self._request_id

    def _make_request(
        self, method: str, params: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Make a JSON-RPC request.

        Args:
            method: JSON-RPC method name
            params: Method parameters

        Returns:
            Request dict
        """
        request = {
            "jsonrpc": "2.0",
            "id": self._get_next_id(),
            "method": method,
        }
        if params:
            request["params"] = params
        return request

    def _send_http(self, request: dict[str, Any]) -> MCPResponse:
        """Send request over HTTP/SSE.

        Args:
            request: JSON-RPC request dict

        Returns:
            MCPResponse
        """
        data = json.dumps(request).encode("utf-8")

        # Build headers with authentication
        headers = {"Content-Type": "application/json"}
        if self.auth_type == "cookie" and self.auth_token:
            headers["Cookie"] = f"sessionId={self.auth_token}"
        elif self.auth_type == "bearer" and self.auth_token:
            headers["Authorization"] = f"Bearer {self.auth_token}"

        # Add custom headers
        headers.update(self.custom_headers)

        req = urllib.request.Request(
            self.server_url,
            data=data,
            headers=headers,
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                response_data = json.loads(response.read().decode("utf-8"))
                return MCPResponse(
                    jsonrpc=response_data.get("jsonrpc", "2.0"),
                    id=response_data.get("id"),
                    result=response_data.get("result"),
                    error=response_data.get("error"),
                )
        except urllib.error.HTTPError as e:
            error_data = None
            try:
                error_data = json.loads(e.read().decode("utf-8"))
            except Exception:
                pass

            return MCPResponse(
                jsonrpc="2.0",
                id=request["id"],
                result=None,
                error={"code": e.code, "message": e.reason, "data": error_data},
            )
        except urllib.error.URLError as e:
            return MCPResponse(
                jsonrpc="2.0",
                id=request["id"],
                result=None,
                error={"code": -32001, "message": f"Connection error: {e.reason}"},
            )
        except Exception as e:
            return MCPResponse(
                jsonrpc="2.0",
                id=request["id"],
                result=None,
                error={"code": -32000, "message": str(e)},
            )

    def _connect_sse(self) -> None:
        """Start SSE connection and background reader thread.

        This method starts the background thread which:
        1. Opens the SSE connection
        2. Reads the endpoint event
        3. Continues reading events
        """
        # Start the background thread that will manage the SSE connection
        if not self._sse_thread or not self._sse_thread.is_alive():
            self._sse_thread = threading.Thread(target=self._read_sse_events, daemon=True)
            self._sse_thread.start()

        # Wait for the thread to get the endpoint
        self._ready_event.wait(timeout=self.timeout)

        if not self._message_endpoint:
            raise MCPServerError("Failed to get SSE message endpoint")

    def _resolve_endpoint_url(self, endpoint_path: str) -> str:
        """Resolve the message endpoint URL from SSE event data.

        Args:
            endpoint_path: Endpoint path from SSE event (e.g., "/*/message?sessionId=...")

        Returns:
            Full message endpoint URL
        """
        # If endpoint_path is already a full URL, return it as is
        if endpoint_path.startswith('http://') or endpoint_path.startswith('https://'):
            return endpoint_path

        # Extract the base URL from server_url
        from urllib.parse import urlparse, urlunparse

        parsed = urlparse(self.server_url)
        base_url = urlunparse((parsed.scheme, parsed.netloc, '', '', '', ''))

        # Replace /* with actual path if needed
        # For gitmcp.io: https://gitmcp.io/docs/sse -> message endpoint is /docs/message
        if endpoint_path.startswith('/*'):
            # Remove /sse suffix properly (not greedy rstrip)
            path = parsed.path
            if path.endswith('/sse'):
                path = path[:-4]
            elif path.endswith('/sse/'):
                path = path[:-5]
            path = path.rstrip('/')
            endpoint_path = endpoint_path.replace('/*', path, 1)

        return base_url + endpoint_path

    def _parse_sse_events(self, data: str) -> list[tuple[str, str]]:
        """Parse SSE events from raw data.

        Args:
            data: Raw SSE data string

        Returns:
            List of (event_type, event_data) tuples
        """
        events = []
        lines = data.split('\n')
        current_event = None
        current_data = []

        for line in lines:
            line = line.strip()
            if not line:
                # Empty line marks end of event
                if current_event:
                    events.append((current_event, '\n'.join(current_data)))
                    current_event = None
                    current_data = []
            elif line.startswith('event: '):
                current_event = line[7:].strip()
            elif line.startswith('data: '):
                current_data.append(line[6:].strip())

        # Handle last event if not terminated by empty line
        if current_event:
            events.append((current_event, '\n'.join(current_data)))

        return events

    def _read_sse_events(self):
        """Background thread to manage SSE connection and read events.

        This method:
        1. Opens the SSE connection
        2. Reads the 'endpoint' event to get the message endpoint URL
        3. Continuously reads events and processes responses
        """
        headers = {
            'Accept': 'text/event-stream',
            'User-Agent': 'Mozilla/5.0 (compatible; MCPClient/1.0)'
        }

        # Add authentication headers
        if self.auth_type == "cookie" and self.auth_token:
            headers['Cookie'] = f"sessionId={self.auth_token}"
        elif self.auth_type == "bearer" and self.auth_token:
            headers['Authorization'] = f"Bearer {self.auth_token}"

        # Add custom headers
        headers.update(self.custom_headers)

        req = urllib.request.Request(
            self.server_url,
            headers=headers
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                buffer = ''

                while True:
                    chunk = response.read1(1024)
                    if not chunk:
                        break

                    buffer += chunk.decode('utf-8', errors='ignore')
                    events = self._parse_sse_events(buffer)

                    for event_type, event_data in events:
                        if event_type == 'endpoint':
                            # Got the message endpoint URL
                            self._message_endpoint = self._resolve_endpoint_url(event_data)
                            self._ready_event.set()

                        elif event_type == 'message':
                            # Parse JSON-RPC response
                            try:
                                msg_data = json.loads(event_data)
                                msg_id = msg_data.get('id')

                                with self._sse_lock:
                                    if msg_id in self._response_events:
                                        self._responses[msg_id] = msg_data
                                        self._response_events[msg_id].set()
                            except (json.JSONDecodeError, KeyError):
                                pass

                    # Clear processed events from buffer
                    # (In a production implementation, we'd handle partial events better)

        except Exception as e:
            # Connection closed or error
            pass

    def _send_via_sse(self, request: dict[str, Any]) -> MCPResponse:
        """Send request via SSE transport.

        Args:
            request: JSON-RPC request dict

        Returns:
            MCPResponse
        """
        # Ensure SSE connection is ready
        if not self._message_endpoint:
            self._ready_event.wait(timeout=self.timeout)
            if not self._message_endpoint:
                return MCPResponse(
                    jsonrpc="2.0",
                    id=request["id"],
                    result=None,
                    error={"code": -32001, "message": "SSE connection not established"},
                )

        # Register response event
        request_id = request["id"]
        with self._sse_lock:
            self._response_events[request_id] = threading.Event()

        # Send request to message endpoint
        data = json.dumps(request).encode("utf-8")

        # Prepare headers with authentication
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; MCPClient/1.0)"
        }

        # Add authentication headers
        if self.auth_type == "cookie" and self.auth_token:
            headers['Cookie'] = f"sessionId={self.auth_token}"
        elif self.auth_type == "bearer" and self.auth_token:
            headers['Authorization'] = f"Bearer {self.auth_token}"

        # Add custom headers
        headers.update(self.custom_headers)

        req = urllib.request.Request(
            self._message_endpoint,
            data=data,
            headers=headers,
        )

        try:
            urllib.request.urlopen(req, timeout=self.timeout)
        except Exception as e:
            with self._sse_lock:
                self._response_events.pop(request_id, None)
            return MCPResponse(
                jsonrpc="2.0",
                id=request["id"],
                result=None,
                error={"code": -32002, "message": f"SSE send failed: {e}"},
            )

        # Wait for response via SSE
        with self._sse_lock:
            event = self._response_events.get(request_id)

        if event:
            event.wait(timeout=self.timeout)
            with self._sse_lock:
                response_data = self._responses.pop(request_id, {})
                self._response_events.pop(request_id, None)
        else:
            response_data = {}

        # Parse response
        if not response_data:
            return MCPResponse(
                jsonrpc="2.0",
                id=request["id"],
                result=None,
                error={"code": -32003, "message": "SSE response timeout"},
            )

        return MCPResponse(
            jsonrpc=response_data.get("jsonrpc", "2.0"),
            id=response_data.get("id"),
            result=response_data.get("result"),
            error=response_data.get("error"),
        )

    def _send(self, method: str, params: dict[str, Any] | None = None) -> MCPResponse:
        """Send a JSON-RPC request.

        Args:
            method: Method name
            params: Method parameters

        Returns:
            MCPResponse
        """
        request = self._make_request(method, params)

        # Use SSE transport if SSE endpoint detected
        if self._is_sse:
            # Start SSE reader thread on first request if not already running
            if not self._sse_thread or not self._sse_thread.is_alive():
                # Establish SSE connection first
                if not self._message_endpoint:
                    self._connect_sse()
                # Start background event reader
                self._sse_thread = threading.Thread(target=self._read_sse_events, daemon=True)
                self._sse_thread.start()
                # Wait a bit for connection to establish
                self._ready_event.wait(timeout=self.timeout)

            return self._send_via_sse(request)
        else:
            return self._send_http(request)

    def _require_success(self, response: MCPResponse) -> Any:
        """Require successful response, raise exception otherwise.

        Args:
            response: MCPResponse to check

        Returns:
            Response result

        Raises:
            MCPServerError: If response indicates an error
        """
        if not response.is_success:
            # MCPServerError accepts message, code, data as constructor args
            # We need to match the signature
            error_msg = response.error.get("message", "Unknown error") if response.error else "Unknown error"
            error_code = response.error.get("code", -32000) if response.error else -32000
            error_data = response.error.get("data") if response.error else None

            raise MCPServerError(error_msg, error_code, error_data)
        return response.result

    def initialize(self, capabilities: dict[str, Any] | None = None) -> dict[str, Any]:
        """Initialize connection to MCP server.

        Args:
            capabilities: Client capabilities to advertise

        Returns:
            Server capabilities
        """
        params = {
            "protocolVersion": "2024-11-05",
            "capabilities": capabilities or {},
            "clientInfo": {
                "name": "cli4agent",
                "version": "0.1.0",
            },
        }
        response = self._send("initialize", params)
        return self._require_success(response)

    def list_tools(self) -> list[dict[str, Any]]:
        """List available tools from MCP server.

        Returns:
            List of tool definitions
        """
        response = self._send("tools/list")
        result = self._require_success(response)
        return result.get("tools", [])

    def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        """Call a tool on the MCP server.

        Args:
            name: Tool name
            arguments: Tool arguments

        Returns:
            Tool result
        """
        params = {
            "name": name,
            "arguments": arguments,
        }
        response = self._send("tools/call", params)
        return self._require_success(response)

    def list_resources(self) -> list[dict[str, Any]]:
        """List available resources from MCP server.

        Returns:
            List of resource definitions
        """
        response = self._send("resources/list")
        result = self._require_success(response)
        return result.get("resources", [])

    def read_resource(self, uri: str) -> Any:
        """Read a resource from MCP server.

        Args:
            uri: Resource URI

        Returns:
            Resource content
        """
        response = self._send("resources/read", {"uri": uri})
        return self._require_success(response)

    def list_prompts(self) -> list[dict[str, Any]]:
        """List available prompts from MCP server.

        Returns:
            List of prompt definitions
        """
        response = self._send("prompts/list")
        result = self._require_success(response)
        return result.get("prompts", [])

    def get_prompt(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        """Get a prompt from MCP server.

        Args:
            name: Prompt name
            arguments: Prompt arguments

        Returns:
            Prompt content
        """
        params = {"name": name}
        if arguments:
            params["arguments"] = arguments
        response = self._send("prompts/get", params)
        return self._require_success(response)

    def close(self):
        """Close connection to MCP server."""
        # Clean up SSE thread
        if self._sse_thread and self._sse_thread.is_alive():
            # Thread is daemon, so it will be cleaned up automatically
            # Just clear references
            self._sse_thread = None
        # Clear SSE state
        self._message_endpoint = None
        self._sse_events.clear()
        self._responses.clear()
        self._response_events.clear()
        self._ready_event.clear()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
