"""stdio transport for the SDAT Codex Plugin MCP server.

Reads JSON-RPC requests from stdin, dispatches to registered tool handlers,
and writes JSON-RPC responses to stdout. Fully offline; no network stack used.
"""

from __future__ import annotations

import json
import sys
from typing import Any, Callable

from mcp_server.safety.guards import sanitize_error


class StdioTransport:
    """stdio-based JSON-RPC transport for the MCP server."""

    def __init__(self) -> None:
        self._handlers: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {}

    # ------------------------------------------------------------------
    # Handler registration
    # ------------------------------------------------------------------

    def register_tool(self, name: str, handler: Callable[[dict[str, Any]], dict[str, Any]]) -> None:
        """Register a tool handler by name."""
        self._handlers[name] = handler

    def get_tool_names(self) -> list[str]:
        """Return the list of registered tool names."""
        return sorted(self._handlers.keys())

    # ------------------------------------------------------------------
    # Request handling
    # ------------------------------------------------------------------

    def _handle_request(self, request: dict[str, Any]) -> dict[str, Any]:
        """Handle a single JSON-RPC request and return a response dict."""
        method = request.get("method")
        params = request.get("params") or {}
        req_id = request.get("id")

        # JSON-RPC protocol methods
        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {
                        "name": "sdat-codex-mcp",
                        "version": "1.2.0",
                    },
                    "capabilities": {
                        "tools": {
                            "listChanged": False,
                        },
                    },
                },
            }

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "tools": [
                        {
                            "name": name,
                            "description": _TOOL_DESCRIPTIONS.get(name, ""),
                            "inputSchema": _TOOL_INPUT_SCHEMAS.get(name, {
                                "type": "object",
                                "properties": {},
                                "additionalProperties": False,
                            }),
                        }
                        for name in self.get_tool_names()
                    ],
                },
            }

        if method == "tools/call":
            tool_name = params.get("name")
            arguments = params.get("arguments") or {}
            if tool_name not in self._handlers:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {
                        "code": -32601,
                        "message": f"Tool not found: {tool_name}",
                    },
                }
            try:
                result = self._handlers[tool_name](arguments)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": result,
                }
            except Exception as exc:  # noqa: BLE001
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": sanitize_error(exc),
                }

        # Unknown method
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32601,
                "message": f"Method not found: {method}",
            },
        }

    # ------------------------------------------------------------------
    # Main loop
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Read JSON-RPC lines from stdin and write responses to stdout."""
        stdin = sys.stdin
        stdout = sys.stdout

        for line in stdin:
            line = line.strip()
            if not line:
                continue
            try:
                request = json.loads(line)
            except json.JSONDecodeError:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {
                        "code": -32700,
                        "message": "Parse error: invalid JSON",
                    },
                }
                stdout.write(json.dumps(error_response) + "\n")
                stdout.flush()
                continue

            response = self._handle_request(request)
            stdout.write(json.dumps(response) + "\n")
            stdout.flush()


# ----------------------------------------------------------------------
# Tool metadata (descriptions and input schemas) for tools/list
# ----------------------------------------------------------------------

_TOOL_DESCRIPTIONS: dict[str, str] = {
    "sdat_audit": "Run a deterministic SDAT architecture audit on a target codebase.",
    "sdat_scan": "Extract AST evidence facts from a target codebase.",
    "sdat_extract_evidence": "Extract Common Evidence Model bundles grouped by concept.",
    "sdat_evaluate_concepts": "Evaluate system-design concepts against extracted evidence.",
    "sdat_render_report": "Render Jinja2 audit reports from decisions.",
    "sdat_run_swarm": "Run SDAT foundation and domain swarm agents.",
    "sdat_ai_enrich": "Optional AI enrichment of audit findings (fail-open to deterministic).",
    "sdat_classify": "Classify project workload type.",
    "sdat_config_show": "Show active SDAT configuration (sanitized, no secrets).",
    "sdat_version": "Return SDAT package version.",
}

_TOOL_INPUT_SCHEMAS: dict[str, dict[str, Any]] = {
    "sdat_audit": {
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Path to the codebase to audit."},
            "project_type": {"type": "string", "description": "Optional workload classification override."},
            "no_ai": {"type": "boolean", "description": "Run in deterministic offline mode (no AI)."},
            "output_dir": {"type": "string", "description": "Output directory for reports (default: docs/audit)."},
        },
        "required": ["target"],
        "additionalProperties": False,
    },
    "sdat_scan": {
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Path to the codebase to scan."},
            "language": {"type": "string", "description": "Optional language filter (python, typescript, go, rust, c_cpp, php, java, ruby, swift, dart)."},
        },
        "required": ["target"],
        "additionalProperties": False,
    },
    "sdat_extract_evidence": {
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Path to the codebase to extract evidence from."},
        },
        "required": ["target"],
        "additionalProperties": False,
    },
    "sdat_evaluate_concepts": {
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Path to the codebase to evaluate."},
            "project_type": {"type": "string", "description": "Optional workload classification override."},
        },
        "required": ["target"],
        "additionalProperties": False,
    },
    "sdat_render_report": {
        "type": "object",
        "properties": {
            "decisions": {"type": "string", "description": "JSON string of decisions to render."},
            "output_dir": {"type": "string", "description": "Output directory for reports."},
        },
        "required": ["decisions", "output_dir"],
        "additionalProperties": False,
    },
    "sdat_run_swarm": {
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Path to the codebase for swarm analysis."},
            "max_workers": {"type": "integer", "description": "Maximum concurrent workers (default 4)."},
        },
        "required": ["target"],
        "additionalProperties": False,
    },
    "sdat_ai_enrich": {
        "type": "object",
        "properties": {
            "findings": {"type": "string", "description": "JSON string of findings to enrich."},
            "provider": {"type": "string", "description": "Optional AI provider override."},
        },
        "required": ["findings"],
        "additionalProperties": False,
    },
    "sdat_classify": {
        "type": "object",
        "properties": {
            "target": {"type": "string", "description": "Path to the codebase to classify."},
        },
        "required": ["target"],
        "additionalProperties": False,
    },
    "sdat_config_show": {
        "type": "object",
        "properties": {},
        "additionalProperties": False,
    },
    "sdat_version": {
        "type": "object",
        "properties": {},
        "additionalProperties": False,
    },
}
