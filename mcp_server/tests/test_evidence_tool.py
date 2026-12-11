"""Tests for the sdat_extract_evidence MCP tool."""

from __future__ import annotations

import pytest

from mcp_server.tools.evidence import handle, handle_safe


class TestEvidenceTool:
    def test_extracts_bundles(self):
        result = handle({"target": "D:/claude-tmp/sdat"})
        assert "total_facts" in result
        assert "total_bundles" in result
        assert "bundles" in result
        assert result["total_facts"] > 0
        assert result["total_bundles"] > 0

    def test_returns_bundle_dicts(self):
        result = handle({"target": "D:/claude-tmp/sdat"})
        bundles = result["bundles"]
        assert len(bundles) > 0
        bundle = bundles[0]
        assert "concept_id" in bundle
        assert "facts" in bundle
        assert "peer_patterns" in bundle
        assert "literature_findings" in bundle

    def test_handle_safe_no_error(self):
        result = handle_safe({"target": "D:/claude-tmp/sdat"})
        assert "error" not in result

    def test_missing_target_raises(self):
        with pytest.raises(ValueError):
            handle({})