"""Unit tests for _truncate_text head+tail preservation."""

from mcp_stata.server import _truncate_text


def test_short_text_unchanged():
    assert _truncate_text("hello") == "hello"
    assert _truncate_text(None) is None
    assert _truncate_text("") == ""


def test_text_at_limit_unchanged():
    text = "x" * 5000
    assert _truncate_text(text) == text


def test_long_text_preserves_head_and_tail():
    # Mimic estimation output: model-fit header at the top, coefficients at the bottom.
    header = "Number of obs = 74  R-squared = 0.4996\n"
    body = "filler line\n" * 2000
    footer = "_cons   -5853.696   885.418\n"
    text = header + body + footer

    result = _truncate_text(text)

    assert len(result) < len(text)
    # The header (previously silently dropped by tail-only truncation) survives.
    assert "Number of obs = 74" in result
    # The tail still survives.
    assert "_cons" in result
    # The elision is explicit.
    assert "omitted from the middle" in result


def test_custom_limit_respected():
    text = "a" * 100 + "b" * 100
    result = _truncate_text(text, limit=50)
    assert result.startswith("a" * 25)
    assert result.endswith("b" * 25)
