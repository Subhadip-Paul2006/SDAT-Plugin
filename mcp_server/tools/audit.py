"""sdat_audit MCP tool — run a full deterministic SDAT audit pipeline."""

from __future__ import annotations

from mcp_server.safety.guards import sanitize_error, validate_target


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
    """Run a full SDAT audit on a target codebase."""
    target = arguments.get("target")
    if not target:
        raise ValueError("Missing required parameter: target")

    target_root = validate_target(target)
    project_type = arguments.get("project_type")
    no_ai = bool(arguments.get("no_ai", False))
    output_dir = arguments.get("output_dir", "docs/audit")

    from sdat.orchestrator import run_audit_pipeline

    result = run_audit_pipeline(
        target_root=target_root,
        output_dir=output_dir,
        project_type=project_type,
        enable_ai=not no_ai,
    )

    return {
        "target_root": result.target_root,
        "timestamp": result.timestamp,
        "total_decisions": result.total_decisions,
        "implemented_count": result.implemented_count,
        "missing_count": result.missing_count,
        "misconfigured_count": result.misconfigured_count,
        "requires_external_evidence_count": result.requires_external_evidence_count,
        "insufficient_evidence_count": result.insufficient_evidence_count,
        "decisions": [_serialize_decision(d) for d in result.decisions],
        "inventory_path": result.inventory_path,
        "gaps_path": result.gaps_path,
        "misconfigurations_path": result.misconfigurations_path,
        "remediation_path": result.remediation_path,
        "telemetry_path": result.telemetry_path,
        "ai_enrichment": result.ai_enrichment.to_dict() if result.ai_enrichment else None,
        "warnings": list(result.warnings),
        "project_profile": result.project_profile.to_dict() if result.project_profile and hasattr(result.project_profile, "to_dict") else None,
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
