"""sdat_run_swarm MCP tool — run SDAT foundation and domain swarm agents."""

from __future__ import annotations

from mcp_server.safety.guards import filter_secret_files, sanitize_error, validate_target


def _serialize_decision(d) -> dict:
    return {
        "concept_id": d.get("concept_id", ""),
        "concept_name": d.get("concept_name", ""),
        "status": d.get("status", "unknown"),
        "priority": d.get("priority", "info"),
        "confidence": d.get("confidence", 0.0),
        "evidence": d.get("evidence", []),
        "misconfiguration": d.get("misconfiguration"),
        "gaps": d.get("gaps", []),
        "recommendation": d.get("recommendation", ""),
    }


def handle(arguments: dict) -> dict:
    """Run SDAT swarm agents on a target codebase and return merged decisions."""
    target = arguments.get("target")
    if not target:
        raise ValueError("Missing required parameter: target")

    target_root = validate_target(target)
    max_workers = int(arguments.get("max_workers", 4))

    from sdat.models import SignalBridge
    from sdat.swarm.orchestrator import SwarmOrchestrator
    from sdat.swarm.registry import get_default_agent_registry

    from sdat.classifier import ProjectWorkloadClassifier
    from sdat.evidence.aggregator import EvidenceAggregator
    from sdat.knowledge import build_canonical_registry
    from sdat.scanners.registry import REGISTRY
    from sdat.telemetry.tracker import AuditTelemetry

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

    aggregator = EvidenceAggregator(target_root=target_root)
    correlated_facts = aggregator.correlate(all_facts)
    bundles = aggregator.aggregate(all_facts)

    # Classify project
    classifier = ProjectWorkloadClassifier(target_root=target_root)
    profile = classifier.classify(correlated_facts=correlated_facts)

    # Build project context
    build_canonical_registry()
    project_context: dict = {
        "target_root": str(target_root),
        "run_id": "swarm_run",
        "project_type": profile.primary_type,
        "project_profile": profile.to_dict() if hasattr(profile, "to_dict") else {},
        "classification": profile.to_classification_dict() if hasattr(profile, "to_classification_dict") else {},
        "evidence_facts": correlated_facts,
        "signals": [SignalBridge.to_legacy_signal(f) for f in correlated_facts],
        "bundles": bundles,
        "knowledge_graph": None,
        "architectural_findings": [],
        "context_retriever": None,
        "intelligence_metadata": {
            "total_symbols": 0,
            "total_files": 0,
            "has_graph": False,
        },
    }

    # Get agents and run swarm
    agent_registry = get_default_agent_registry()
    swarm_agents, _ = agent_registry.resolve_dispatch_plan(
        config=None,
        project_context=project_context,
        correlated_facts=correlated_facts,
        project_profile=profile,
    )

    telemetry = AuditTelemetry(run_id="swarm_run")
    orchestrator = SwarmOrchestrator(
        max_workers=max_workers,
        agent_timeout_seconds=30.0,
        max_retries=2,
        backoff_base_seconds=0.25,
        cache=None,
        telemetry=telemetry,
        event_callback=None,
    )

    merged_output = orchestrator.run_swarm(swarm_agents, project_context)

    return {
        "target": str(target_root),
        "project_type": profile.primary_type,
        "total_decisions": len(merged_output.decisions),
        "decisions": [_serialize_decision(d) for d in merged_output.decisions],
        "warnings": list(merged_output.warnings),
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
