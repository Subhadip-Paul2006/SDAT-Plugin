"""sdat_scan MCP tool — extract AST evidence facts from a target codebase."""

from __future__ import annotations

from mcp_server.safety.guards import filter_secret_files, sanitize_error, validate_target


def _serialize_fact(fact) -> dict:
    """Serialize an EvidenceFact to a plain dict."""
    return {
        "kind": fact.kind.value if hasattr(fact.kind, "value") else str(fact.kind),
        "subject": fact.subject,
        "language": fact.language,
        "file_path": str(fact.file_path),
        "line_range": list(fact.line_range) if fact.line_range else [],
        "snippet": fact.snippet,
        "scope": fact.scope,
        "library": fact.library,
        "framework": fact.framework,
        "call_target": fact.call_target,
        "timeout_observed": fact.timeout_observed,
        "ttl_observed": fact.ttl_observed,
        "extraction_confidence": fact.extraction_confidence,
        "identifier_hints": list(fact.identifier_hints),
    }


def handle(arguments: dict) -> dict:
    """Scan a target codebase and return extracted EvidenceFact dicts."""
    target = arguments.get("target")
    if not target:
        raise ValueError("Missing required parameter: target")

    target_root = validate_target(target)
    language_filter = arguments.get("language")

    from sdat.scanners.registry import REGISTRY

    all_facts = []
    scanned_files = []
    enabled_languages = []

    for lang_name, conf in REGISTRY.items():
        if not conf.get("enabled", False):
            continue
        scanner_cls = conf.get("scanner_class")
        if not scanner_cls:
            continue
        if language_filter and lang_name != language_filter:
            continue

        enabled_languages.append(lang_name)
        try:
            scanner = scanner_cls()
        except Exception:
            continue

        default_excludes = {
            "venv", ".venv", "__pycache__", "node_modules", ".git", "dist",
            "build", ".sdat_cache", ".sdat-cache", ".ruff_cache", ".pytest_cache",
            ".gemini", ".kilo", "vendor",
        }
        try:
            discovered = scanner.discover_files(target_root, exclude_dirs=default_excludes)
        except TypeError:
            discovered = scanner.discover_files(target_root)

        discovered = filter_secret_files(discovered)
        scanned_files.extend(discovered)

        for file_path in discovered:
            try:
                facts = scanner.scan_file_evidence(file_path)
                all_facts.extend(facts)
            except Exception:
                continue

    return {
        "target": str(target_root),
        "language_filter": language_filter,
        "enabled_languages": enabled_languages,
        "files_scanned": len(scanned_files),
        "facts": [_serialize_fact(f) for f in all_facts],
        "total_facts": len(all_facts),
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
