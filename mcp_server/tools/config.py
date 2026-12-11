"""sdat_config_show MCP tool — show active SDAT configuration (sanitized)."""

from __future__ import annotations

from mcp_server.safety.guards import sanitize_error


def handle(arguments: dict) -> dict:
    """Load and return the active SDAT configuration, sanitized of secrets."""
    from sdat.config import load_config

    config_path = arguments.get("config_path")
    config = load_config(config_path) if config_path else load_config()

    return {
        "source_path": str(config.source_path),
        "scanners": list(config.scanners),
        "max_files_per_scan": config.max_files_per_scan,
        "file_size_limit_mb": config.file_size_limit_mb,
        "exclude_paths": list(config.exclude_paths),
        "timeout_seconds": config.timeout_seconds,
        "agent_timeout_seconds": config.agent_timeout_seconds,
        "max_workers": config.max_workers,
        "context_budget_tokens": config.context_budget_tokens,
        "max_output_tokens": config.max_output_tokens,
        "ai_provider": config.ai_provider,
        "ai_model": config.ai_model,
        "max_ai_retries": config.max_ai_retries,
        "project_type": config.project_type,
        "foundation_agents": list(config.foundation_agents),
        "domain_agents": list(config.domain_agents),
        "research_enabled": config.research_enabled,
        # API keys and credentials are intentionally omitted (sanitized output).
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
