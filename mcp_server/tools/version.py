"""sdat_version MCP tool — return SDAT package version."""

from __future__ import annotations

from mcp_server.safety.guards import sanitize_error


def handle(arguments: dict) -> dict:
    """Return SDAT version information."""
    try:
        from sdat import __version__ as sdat_version
    except ImportError:  # pragma: no cover - defensive
        sdat_version = "unknown"

    return {
        "sdat_version": sdat_version,
        "plugin_version": "1.2.0",
        "alignment": "plugin tracks sdat-niriksha version",
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
