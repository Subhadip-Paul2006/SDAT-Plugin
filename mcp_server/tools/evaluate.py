"""sdat_evaluate_concepts MCP tool — evaluate system-design concepts against evidence."""

from __future__ import annotations

from sdat.models import FileSignals, Signal, SignalBridge

from mcp_server.safety.guards import filter_secret_files, sanitize_error, validate_target


def _serialize_decision(d) -> dict:
    return {
        "concept_id": d.concept_id,
        "concept_name": d.concept_name,
        "status": d.status.value if hasattr(d.status, "value") else str(d.status),
        "priority": d.priority.value if hasattr(d.priority, "value") else str(d.priority),
        "confidence": d.confidence,
        "evidence": [
            {
                "file": e.file,
                "line": e.line,
                "snippet": e.snippet,
                "note": e.note,
            }
            for e in d.evidence
        ],
        "misconfiguration": d.misconfiguration,
        "gaps": d.gaps,
        "recommendation": d.recommendation,
    }


def handle(arguments: dict) -> dict:
    """Evaluate concepts against extracted evidence and return decisions."""
    target = arguments.get("target")
    if not target:
        raise ValueError("Missing required parameter: target")

    target_root = validate_target(target)
    project_type = arguments.get("project_type")

    from sdat.rules.engine import build_decisions

    from sdat.evidence.aggregator import EvidenceAggregator
    from sdat.scanners.registry import REGISTRY

    # Extract evidence facts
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

    # Aggregate into bundles
    aggregator = EvidenceAggregator(target_root=target_root)
    aggregator.correlate(all_facts)
    bundles = aggregator.aggregate(all_facts)

    # Build file signals from bundles for the decision engine
    file_signals_by_file: dict[str, list[Signal]] = {}
    for bundle in bundles:
        for fact in bundle.facts:
            signal = SignalBridge.to_legacy_signal(fact, concept_id=bundle.concept_id)
            file_signals_by_file.setdefault(str(fact.file_path), []).append(signal)

    file_signals: list[FileSignals] = [
        FileSignals(file=fp, signals=sigs) for fp, sigs in file_signals_by_file.items()
    ]

    decisions = build_decisions(file_signals, project_type=project_type or "backend")

    return {
        "target": str(target_root),
        "project_type": project_type or "backend",
        "total_facts": len(all_facts),
        "total_bundles": len(bundles),
        "total_decisions": len(decisions),
        "decisions": [_serialize_decision(d) for d in decisions],
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
