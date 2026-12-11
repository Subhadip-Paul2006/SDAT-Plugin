"""SDAT Codex Plugin MCP server entry point.

Registers all 10 MCP tools over stdio transport and runs the JSON-RPC request loop.
Each tool handler delegates to SDAT's public interfaces without copying business logic.
Safety guards (drive-root rejection, secret-file exclusion) run before every call.
"""

from __future__ import annotations

import os
import site
import sys

# Ensure `import sdat` resolves to sdat-niriksha (installed via PyPI at
# site-packages) rather than an incomplete local `sdat/` directory that may
# shadow it on sys.path (e.g. when running from the SDAT clone checkout).
_repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (_repo_root, ""):
    if _p in sys.path:
        sys.path.remove(_p)
for _sp in reversed(site.getsitepackages()):
    if _sp in sys.path:
        sys.path.remove(_sp)
    sys.path.insert(0, _sp)

from mcp_server.tools.ai_enrich import handle_safe as ai_enrich_handler  # noqa: E402
from mcp_server.tools.audit import handle_safe as audit_handler  # noqa: E402
from mcp_server.tools.classify import handle_safe as classify_handler  # noqa: E402
from mcp_server.tools.config import handle_safe as config_handler  # noqa: E402
from mcp_server.tools.evaluate import handle_safe as evaluate_handler  # noqa: E402
from mcp_server.tools.evidence import handle_safe as evidence_handler  # noqa: E402
from mcp_server.tools.render import handle_safe as render_handler  # noqa: E402
from mcp_server.tools.scan import handle_safe as scan_handler  # noqa: E402
from mcp_server.tools.swarm import handle_safe as swarm_handler  # noqa: E402
from mcp_server.tools.version import handle_safe as version_handler  # noqa: E402
from mcp_server.transport.stdio import StdioTransport  # noqa: E402

TOOL_REGISTRY: dict[str, callable] = {
    "sdat_audit": audit_handler,
    "sdat_scan": scan_handler,
    "sdat_extract_evidence": evidence_handler,
    "sdat_evaluate_concepts": evaluate_handler,
    "sdat_render_report": render_handler,
    "sdat_run_swarm": swarm_handler,
    "sdat_ai_enrich": ai_enrich_handler,
    "sdat_classify": classify_handler,
    "sdat_config_show": config_handler,
    "sdat_version": version_handler,
}


def main() -> None:
    """Start the MCP server over stdio."""
    transport = StdioTransport()
    for name, handler in TOOL_REGISTRY.items():
        transport.register_tool(name, handler)
    transport.run()


if __name__ == "__main__":
    main()
