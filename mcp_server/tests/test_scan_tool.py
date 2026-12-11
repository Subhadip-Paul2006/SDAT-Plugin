"""Tests for the sdat_scan MCP tool."""

from __future__ import annotations

import pytest

from mcp_server.tools.scan import handle, handle_safe


class TestScanTool:
    def test_scans_sdat_python_files(self):
        result = handle({"target": "D:/claude-tmp/sdat", "language": "python"})
        assert "files_scanned" in result
        assert "total_facts" in result
        assert "facts" in result
        assert result["files_scanned"] > 0
        assert result["total_facts"] > 0
        assert result["enabled_languages"] == ["python"]

    def test_returns_fact_dicts(self):
        result = handle({"target": "D:/claude-tmp/sdat", "language": "python"})
        facts = result["facts"]
        assert len(facts) > 0
        fact = facts[0]
        assert "kind" in fact
        assert "subject" in fact
        assert "file_path" in fact
        assert "language" in fact
        assert "snippet" in fact

    def test_handle_safe_no_error(self):
        result = handle_safe({"target": "D:/claude-tmp/sdat", "language": "python"})
        assert "error" not in result

    def test_missing_target_raises(self):
        with pytest.raises(ValueError):
            handle({})