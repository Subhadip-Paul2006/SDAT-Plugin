"""Tests for the sdat_audit MCP tool (end-to-end pipeline)."""

from __future__ import annotations

import pytest

from mcp_server.tools.audit import handle, handle_safe


class TestAuditTool:
    def test_runs_full_audit(self):
        result = handle({"target": "D:/claude-tmp/sdat", "no_ai": True})
        assert "total_decisions" in result
        assert "implemented_count" in result
        assert "missing_count" in result
        assert "misconfigured_count" in result
        assert "inventory_path" in result
        assert "gaps_path" in result
        assert "misconfigurations_path" in result
        assert result["total_decisions"] > 0

    def test_returns_decision_dicts(self):
        result = handle({"target": "D:/claude-tmp/sdat", "no_ai": True})
        decisions = result["decisions"]
        assert len(decisions) > 0
        decision = decisions[0]
        assert "concept_id" in decision
        assert "status" in decision
        assert "evidence" in decision

    def test_no_ai_flag(self):
        result = handle({"target": "D:/claude-tmp/sdat", "no_ai": True})
        ai = result.get("ai_enrichment")
        # AI enrichment may be present but not available (no provider)
        assert ai is None or ai.get("available") is False

    def test_handle_safe_no_error(self):
        result = handle_safe({"target": "D:/claude-tmp/sdat", "no_ai": True})
        assert "error" not in result

    def test_missing_target_raises(self):
        with pytest.raises(ValueError):
            handle({})