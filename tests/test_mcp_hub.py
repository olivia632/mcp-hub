"""Tests for __init__ module."""

from mcp_hub import MCPHubServer


def test_imports():
    """Test that main module imports correctly."""
    assert MCPHubServer is not None
