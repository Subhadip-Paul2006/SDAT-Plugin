"""Tests for the MCP server tool registration."""

from __future__ import annotations

from mcp_server.server import TOOL_REGISTRY


class TestServerRegistration:
    def test_all_10_tools_registered(self):
        expected = {
            "sdat_audit",
            "sdat_scan",
            "sdat_extract_evidence",
            "sdat_evaluate_concepts",
            "sdat_render_report",
            "sdat_run_swarm",
            "sdat_ai_enrich",
            "sdat_classify",
            "sdat_config_show",
            "sdat_version",
        }
        assert set(TOOL_REGISTRY.keys()) == expected

    def test_all_handlers_are_callable(self):
        for name, handler in TOOL_REGISTRY.items():
            assert callable(handler), f"{name} handler is not callable"