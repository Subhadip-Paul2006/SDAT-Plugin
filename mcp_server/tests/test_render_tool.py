"""Tests for the sdat_render_report MCP tool."""

from __future__ import annotations

from pathlib import Path

import pytest

from mcp_server.tools.render import handle, handle_safe


class TestRenderTool:
    def test_renders_reports(self, sample_decisions_json, tmp_path):
        output_dir = tmp_path / "reports"
        result = handle({
            "decisions": sample_decisions_json,
            "output_dir": str(output_dir),
            "target_root": ".",
        })
        assert "reports" in result
        reports = result["reports"]
        assert "01-inventory.md" in reports
        assert "02-gaps.md" in reports
        assert "03-misconfigurations.md" in reports
        for path in reports.values():
            assert Path(path).exists()

    def test_report_files_have_content(self, sample_decisions_json, tmp_path):
        output_dir = tmp_path / "reports"
        result = handle({
            "decisions": sample_decisions_json,
            "output_dir": str(output_dir),
            "target_root": ".",
        })
        inventory_path = Path(result["reports"]["01-inventory.md"])
        content = inventory_path.read_text(encoding="utf-8")
        assert "foundation.caching" in content or "Caching" in content

    def test_handle_safe_no_error(self, sample_decisions_json, tmp_path):
        output_dir = tmp_path / "reports"
        result = handle_safe({
            "decisions": sample_decisions_json,
            "output_dir": str(output_dir),
            "target_root": ".",
        })
        assert "error" not in result

    def test_missing_decisions_raises(self):
        with pytest.raises(ValueError):
            handle({"output_dir": "/tmp"})

    def test_missing_output_dir_raises(self, sample_decisions_json):
        with pytest.raises(ValueError):
            handle({"decisions": sample_decisions_json})