"""Tests for the sdat_classify MCP tool."""

from __future__ import annotations

import pytest

from mcp_server.tools.classify import handle, handle_safe


class TestClassifyTool:
    def test_classifies_sdat_repo(self):
        result = handle({"target": "D:/claude-tmp/sdat"})
        assert "primary_type" in result
        assert "confidence" in result
        assert "languages" in result
        assert "frameworks" in result
        assert result["primary_type"] is not None
        assert isinstance(result["confidence"], (int, float))

    def test_handle_safe_no_error(self):
        result = handle_safe({"target": "D:/claude-tmp/sdat"})
        assert "error" not in result

    def test_missing_target_raises(self):
        with pytest.raises(ValueError):
            handle({})