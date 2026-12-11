"""Tests for the sdat_version MCP tool."""

from __future__ import annotations

from mcp_server.tools.version import handle, handle_safe


class TestVersionTool:
    def test_returns_sdat_version(self):
        result = handle({})
        assert "sdat_version" in result
        assert result["sdat_version"] == "1.2"
        assert result["plugin_version"] == "1.2.0"
        assert "alignment" in result

    def test_handle_safe_wraps_errors(self):
        result = handle_safe({})
        assert "error" not in result
        assert result["sdat_version"] == "1.2"