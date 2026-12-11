"""Tests for the sdat_evaluate_concepts MCP tool."""

from __future__ import annotations

import pytest

from mcp_server.tools.evaluate import handle, handle_safe


class TestEvaluateTool:
    def test_evaluates_concepts(self):
        result = handle({"target": "D:/claude-tmp/sdat"})
        assert "total_decisions" in result
        assert "decisions" in result
        assert result["total_decisions"] > 0
        assert len(result["decisions"]) == result["total_decisions"]

    def test_returns_decision_dicts(self):
        result = handle({"target": "D:/claude-tmp/sdat"})
        decisions = result["decisions"]
        assert len(decisions) > 0
        decision = decisions[0]
        assert "concept_id" in decision
        assert "concept_name" in decision
        assert "status" in decision
        assert "priority" in decision
        assert "confidence" in decision
        assert "evidence" in decision

    def test_handle_safe_no_error(self):
        result = handle_safe({"target": "D:/claude-tmp/sdat"})
        assert "error" not in result

    def test_missing_target_raises(self):
        with pytest.raises(ValueError):
            handle({})