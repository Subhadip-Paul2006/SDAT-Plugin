"""Tests for the sdat_config_show MCP tool."""

from __future__ import annotations

from mcp_server.tools.config import handle, handle_safe


class TestConfigTool:
    def test_returns_sanitized_config(self):
        result = handle({})
        assert "scanners" in result
        assert "ai_provider" in result
        assert "project_type" in result
        assert "max_workers" in result
        # API keys must NOT be present
        assert "api_key" not in result
        assert "secret" not in str(result).lower()

    def test_ai_provider_is_none_by_default(self):
        result = handle({})
        assert result["ai_provider"] == "none"

    def test_scanners_list_non_empty(self):
        result = handle({})
        assert isinstance(result["scanners"], list)
        assert len(result["scanners"]) > 0

    def test_handle_safe_no_error(self):
        result = handle_safe({})
        assert "error" not in result