"""String escaping utilities for code generation templates."""


def escape_help_text(text: str) -> str:
    """Escape text for use in argparse help parameter.

    Handles:
    - Double quotes (")
    - Backslashes (\\)
    - Newlines (\\n)
    - Template special characters ($)

    Args:
        text: Raw description text

    Returns:
        Escaped text safe for use in help="..."
    """
    if not text:
        return ""

    # Escape backslashes first (to avoid double-escaping)
    text = text.replace('\\', '\\\\')

    # Escape double quotes
    text = text.replace('"', '\\"')

    # Convert newlines to spaces (help text should be single line)
    text = text.replace('\n', ' ')
    text = text.replace('\r', ' ')

    # Collapse multiple spaces
    import re
    text = re.sub(r' +', ' ', text)

    # Escape Template special characters
    text = text.replace('$', '$$')

    return text.strip()


def escape_docstring_text(text: str) -> str:
    r"""Escape text for use in Python docstring.

    Handles:
    - Triple quotes (\"\"\")
    - Backslashes (\\)
    - Template special characters ($)

    Args:
        text: Raw description text

    Returns:
        Escaped text safe for use in docstrings
    """
    if not text:
        return ""

    # Escape backslashes first
    text = text.replace('\\', '\\\\')

    # Escape triple quotes
    text = text.replace('"""', '\\"\\"\\"')

    # Escape Template special characters
    text = text.replace('$', '$$')

    return text
