"""sdat_extract_evidence MCP tool — extract CEM evidence bundles grouped by concept."""

from __future__ import annotations

from mcp_server.safety.guards import filter_secret_files, sanitize_error, validate_target


def _serialize_fact(fact) -> dict:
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


def _serialize_bundle(bundle) -> dict:
    return {
        "concept_id": bundle.concept_id,
        "facts": [_serialize_fact(f) for f in bundle.facts],
        "peer_patterns": list(bundle.peer_patterns),
        "literature_findings": list(bundle.literature_findings),
    }


def handle(arguments: dict) -> dict:
    """Extract CEM evidence bundles from a target codebase."""
    target = arguments.get("target")
    if not target:
        raise ValueError("Missing required parameter: target")

    target_root = validate_target(target)

    from sdat.evidence.aggregator import EvidenceAggregator
    from sdat.scanners.registry import REGISTRY

    all_facts = []
    for lang_name, conf in REGISTRY.items():
        if not conf.get("enabled", False):
            continue
        scanner_cls = conf.get("scanner_class")
        if not scanner_cls:
            continue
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
        for file_path in discovered:
            try:
                facts = scanner.scan_file_evidence(file_path)
                all_facts.extend(facts)
            except Exception:
                continue

    aggregator = EvidenceAggregator(target_root=target_root)
    bundles = aggregator.aggregate(all_facts)

    return {
        "target": str(target_root),
        "total_facts": len(all_facts),
        "total_bundles": len(bundles),
        "bundles": [_serialize_bundle(b) for b in bundles],
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
