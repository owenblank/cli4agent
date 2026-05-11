"""Tests for template string escaping utilities."""

import pytest

from cli4agent.utils.template_escape import escape_docstring_text, escape_help_text


class TestEscapeHelpText:
    """Tests for escape_help_text function."""

    def test_escape_double_quotes(self):
        """Test escaping double quotes."""
        assert escape_help_text('Returns "data"') == 'Returns \\"data\\"'

    def test_escape_backslashes(self):
        """Test escaping backslashes."""
        assert escape_help_text('C:\\Users') == 'C:\\\\Users'

    def test_escape_newlines(self):
        """Test converting newlines to spaces."""
        assert escape_help_text('Line 1\nLine 2') == 'Line 1 Line 2'

    def test_escape_carriage_returns(self):
        """Test converting carriage returns to spaces."""
        assert escape_help_text('Line 1\rLine 2') == 'Line 1 Line 2'

    def test_escape_template_special_chars(self):
        """Test escaping Template special characters."""
        assert escape_help_text('Price: $100') == 'Price: $$100'

    def test_combined_special_chars(self):
        """Test multiple special characters together."""
        text = 'Returns "path\\to\\file" on $PATH\nLine 2'
        result = escape_help_text(text)
        assert '"' not in result or '\\"' in result
        assert '\\n' not in result
        assert '$$' in result
        assert 'Line 2' in result

    def test_collapse_multiple_spaces(self):
        """Test collapsing multiple spaces into one."""
        assert escape_help_text('Word1    Word2') == 'Word1 Word2'

    def test_empty_and_none(self):
        """Test handling of empty and None values."""
        assert escape_help_text('') == ''
        assert escape_help_text(None) == ''

    def test_strip_whitespace(self):
        """Test stripping leading/trailing whitespace."""
        assert escape_help_text('  text  ') == 'text'


class TestEscapeDocstringText:
    """Tests for escape_docstring_text function."""

    def test_escape_triple_quotes(self):
        """Test escaping triple quotes."""
        result = escape_docstring_text('Text with """ quotes')
        assert '\\"\\"\\"' in result

    def test_escape_backslashes(self):
        """Test escaping backslashes."""
        assert escape_docstring_text('C:\\Users') == 'C:\\\\Users'

    def test_escape_template_special_chars(self):
        """Test escaping Template special characters."""
        assert escape_docstring_text('Price: $100') == 'Price: $$100'

    def test_preserve_newlines(self):
        """Test that newlines are preserved in docstrings."""
        text = 'Line 1\nLine 2'
        result = escape_docstring_text(text)
        assert '\n' in result

    def test_empty_and_none(self):
        """Test handling of empty and None values."""
        assert escape_docstring_text('') == ''
        assert escape_docstring_text(None) == ''
