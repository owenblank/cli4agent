"""Unified exception hierarchy for cli4agent.

This module defines all custom exceptions used throughout the cli4agent
codebase, providing a consistent error handling interface.
"""

from typing import Any


class Cli4AgentError(Exception):
    """Base exception for all cli4agent errors.

    All custom exceptions in cli4agent inherit from this base class,
    allowing users to catch all cli4agent-specific errors with a single
    except clause.
    """

    pass


class ParseError(Cli4AgentError):
    """Exception raised for parsing errors.

    Raised when parsing schemas, configurations, or other structured data
    fails due to invalid format, missing required fields, or syntax errors.
    """

    pass


class GenerationError(Cli4AgentError):
    """Exception raised for code generation errors.

    Raised when the code generation process fails, such as template
    rendering errors, invalid command definitions, or output writing failures.
    """

    pass


class PackagerError(Cli4AgentError):
    """Exception raised for packaging errors.

    Raised when packaging a generated project into a .pyz file fails,
    such as missing dependencies, invalid project structure, or build failures.
    """

    pass


class MCPServerError(Cli4AgentError):
    """Exception raised for MCP server communication errors.

    Raised when communication with an MCP server fails, such as connection
    errors, timeout errors, or invalid server responses.
    """

    def __init__(self, message: str, code: int = -32000, data: Any = None):
        """Initialize MCP server error.

        Args:
            message: Error message
            code: JSON-RPC error code (default: -32000 for server errors)
            data: Additional error data
        """
        super().__init__(message)
        self.message = message
        self.code = code
        self.data = data
