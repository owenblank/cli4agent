"""Naming conversion utilities for cli4agent."""

import re
from typing import Final

# Common patterns for naming conversion
# Split between lowercase and uppercase: "getUser" → ["get", "User"]
_LOWER_TO_UPPER: Final = re.compile(r"([a-z])([A-Z])")
# Split between uppercase and lowercase, keeping acronyms together
_UPPER_TO_LOWER: Final = re.compile(r"([A-Z]+)([A-Z][a-z])")
_KEBAB_WORD: Final = re.compile(r"[\s_-]+")


def _to_pinyin(s: str) -> str:
    """Convert Chinese characters to Pinyin.

    Args:
        s: Input string that may contain Chinese characters

    Returns:
        String with Chinese converted to Pinyin

    Examples:
        "天气" → "tian_qi"
        "查询API" → "cha_xun_api"
    """
    from pypinyin import lazy_pinyin

    # Get pinyin for the whole string
    # lazy_pinyin returns list where Chinese chars become pinyin,
    # non-Chinese chars remain as-is
    parts = lazy_pinyin(s)

    result: list[str] = []
    prev_was_pinyin = False

    for part in parts:
        # Check if this part is pinyin (lowercase ascii)
        is_pinyin = part.isascii() and part.islower() and part.isalpha()

        if is_pinyin:
            # Add underscore between consecutive pinyin syllables
            if prev_was_pinyin and result:
                result.append('_')
            result.append(part)
            prev_was_pinyin = True
        else:
            # Non-pinyin part (spaces, English words, etc.)
            result.append(part)
            prev_was_pinyin = False

    return ''.join(result)


def _split_camel_pascal(s: str) -> list[str]:
    """Split camelCase or PascalCase string into words.

    Args:
        s: Input string

    Returns:
        List of words

    Examples:
        "getUser" → ["get", "User"]
        "GetUserID" → ["Get", "UserID"]
        "APIResponse" → ["API", "Response"]
        "get user" → ["get", "user"]
    """
    # First, split on whitespace (from existing separators)
    words = s.split()

    # If we have multiple words from whitespace, process each separately
    if len(words) > 1:
        result = []
        for word in words:
            # Split camelCase/PascalCase words further
            sub_words = _split_camel_pascal_single(word)
            result.extend(sub_words)
        return result

    # Single word, process as camelCase/PascalCase
    return _split_camel_pascal_single(s)


def _split_camel_pascal_single(s: str) -> list[str]:
    """Split a single camelCase or PascalCase word.

    Args:
        s: Input word (no spaces)

    Returns:
        List of words
    """
    # First insert split markers
    s = _LOWER_TO_UPPER.sub(r"\1|\2", s)  # "getUser" → "get|User"
    s = _UPPER_TO_LOWER.sub(r"\1|\2", s)  # "GetUserID" → "Get|UserID", "userID" → "userID"

    # Split by the marker
    words = [w for w in s.split("|") if w]
    return words


def to_kebab_case(s: str) -> str:
    """Convert a string to kebab-case.

    Examples:
        getUser → get-user
        GetUserID → get-user-id
        get_user_id → get-user-id
        APIResponse → api-response

    Args:
        s: Input string in any case format

    Returns:
        String converted to kebab-case
    """
    # First, replace existing separators with spaces for uniform handling
    s = _KEBAB_WORD.sub(" ", s)

    # Split into words (handles both separators and camelCase)
    words = _split_camel_pascal(s)

    # Join with hyphens and lowercase
    return "-".join(words).lower()


def to_snake_case(s: str) -> str:
    """Convert a string to snake_case.

    Examples:
        getUser → get_user
        GetUserID → get_user_id
        get-user-id → get_user_id
        UserID → user_id
        公共天气查询 OpenAPI → gong_gong_tian_qi_cha_xun_open_api

    Args:
        s: Input string in any case format, may contain Chinese

    Returns:
        String converted to snake_case
    """
    # First convert Chinese to Pinyin
    s = _to_pinyin(s)

    # First, replace existing separators with spaces for uniform handling
    s = _KEBAB_WORD.sub(" ", s)

    # Split into words (handles both separators and camelCase)
    words = _split_camel_pascal(s)

    # Join with underscores and lowercase
    return "_".join(words).lower()


def to_camel_case(s: str) -> str:
    """Convert a string to camelCase.

    Examples:
        get_user → getUser
        user_id → userId
        UserID → userID

    Args:
        s: Input string in any case format

    Returns:
        String converted to camelCase
    """
    # First, replace existing separators with spaces for uniform handling
    s = _KEBAB_WORD.sub(" ", s)

    # Split camelCase/PascalCase words
    words = _split_camel_pascal(s)

    # Lowercase all words first
    words = [w.lower() for w in words]

    # First word is lowercase, rest are capitalized
    if not words:
        return ""
    return words[0] + "".join(w.capitalize() for w in words[1:])


def to_pascal_case(s: str) -> str:
    """Convert a string to PascalCase.

    Examples:
        get_user → GetUser
        get-user → GetUser
        getUser → GetUser
        userID → UserID

    Args:
        s: Input string in any case format

    Returns:
        String converted to PascalCase
    """
    # First, replace existing separators with spaces for uniform handling
    s = _KEBAB_WORD.sub(" ", s)

    # Split camelCase/PascalCase words
    words = _split_camel_pascal(s)

    # Capitalize each word properly
    # For words that are all uppercase (like ID, API), keep them as-is
    # For words that start with lowercase, capitalize first letter only
    # For mixed case words, capitalize first letter
    result = []
    for word in words:
        if word.isupper():
            # All uppercase acronym - keep as-is
            result.append(word)
        elif word.islower():
            # All lowercase - capitalize first letter
            result.append(word.capitalize())
        else:
            # Mixed case - capitalize first letter, keep rest as-is for acronyms
            result.append(word[0].upper() + word[1:])

    return "".join(result)


def to_upper_camel_case(s: str) -> str:
    """Alias for to_pascal_case."""
    return to_pascal_case(s)


def make_valid_identifier(s: str) -> str:
    """Convert a string to a valid Python identifier.

    Replaces invalid characters with underscores and ensures
    the string doesn't start with a number.

    Examples:
        123abc → _123abc
        get-user → get_user
        user@name → user_name

    Args:
        s: Input string

    Returns:
        Valid Python identifier
    """
    # Replace non-alphanumeric characters (except underscores) with underscores
    s = re.sub(r"[^a-zA-Z0-9_]", "_", s)
    # Ensure it doesn't start with a number
    if s and s[0].isdigit():
        s = "_" + s
    # Ensure it's not empty
    if not s:
        s = "_"
    return s


def make_command_name(s: str) -> str:
    """Convert a string to a CLI command name (kebab-case).

    This is specifically for command names which should use kebab-case.

    Args:
        s: Input string

    Returns:
        Command name in kebab-case
    """
    return to_kebab_case(s)


def make_function_name(s: str) -> str:
    """Convert a string to a Python function name (snake_case).

    Args:
        s: Input string

    Returns:
        Function name in snake_case
    """
    return make_valid_identifier(to_snake_case(s))


def make_class_name(s: str) -> str:
    """Convert a string to a Python class name (PascalCase).

    Args:
        s: Input string

    Returns:
        Class name in PascalCase
    """
    return to_pascal_case(s)
