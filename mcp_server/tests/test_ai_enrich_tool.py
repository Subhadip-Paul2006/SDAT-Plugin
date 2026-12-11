"""Tests for the sdat_ai_enrich MCP tool (fail-open)."""

from __future__ import annotations

import json

import pytest

from mcp_server.tools.ai_enrich import handle, handle_safe


class TestAIEnrichTool:
    def test_fail_open_when_no_ai(self):
        """With no AI provider configured, enrichment returns deterministic fallback."""
        result = handle({"findings": json.dumps([{"concept_id": "test", "status": "missing"}]),})
        assert "available" in result
        assert result["available"] is False
        assert "executive_summary" in result
        assert "execution_mode" in result
        assert result["execution_mode"] == "Deterministic Fallback"

    def test_handle_safe_no_error(self):
        result = handle_safe({"findings": json.dumps([{"concept_id": "test"}])})
        assert result.get("error") is None

    def test_missing_findings_raises(self):
        with pytest.raises(ValueError):
            handle({})