"""sdat_render_report MCP tool — render Jinja2 reports from decisions."""

from __future__ import annotations

from mcp_server.safety.guards import sanitize_error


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
    """Render Jinja2 reports from a list of decision dicts."""
    decisions_json = arguments.get("decisions")
    output_dir = arguments.get("output_dir")
    if not decisions_json:
        raise ValueError("Missing required parameter: decisions")
    if not output_dir:
        raise ValueError("Missing required parameter: output_dir")

    import json
    from pathlib import Path

    from sdat.models import Decision, DecisionStatus, Evidence, Priority
    from sdat.renderer.renderer import (
        render_gaps,
        render_inventory,
        render_misconfigurations,
    )

    raw_decisions = json.loads(decisions_json)
    decisions = []
    for rd in raw_decisions:
        evidence = [
            Evidence(
                file=ev.get("file", ""),
                line=ev.get("line", 0),
                snippet=ev.get("snippet", ""),
                note=ev.get("note", ""),
            )
            for ev in rd.get("evidence", [])
        ]
        decisions.append(Decision(
            concept_id=rd.get("concept_id", ""),
            concept_name=rd.get("concept_name", ""),
            status=DecisionStatus(rd.get("status", "unknown")),
            priority=Priority(rd.get("priority", "info")),
            confidence=rd.get("confidence", 0.0),
            evidence=evidence,
            misconfiguration=rd.get("misconfiguration"),
            gaps=rd.get("gaps", []),
            recommendation=rd.get("recommendation", ""),
        ))

    target_root = arguments.get("target_root", ".")

    written = {
        "01-inventory.md": render_inventory(decisions, target_root),
        "02-gaps.md": render_gaps(decisions, target_root),
        "03-misconfigurations.md": render_misconfigurations(decisions, target_root),
    }

    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    written_paths: dict[str, str] = {}
    for filename, content in written.items():
        path = out_dir / filename
        path.write_text(content, encoding="utf-8")
        written_paths[filename] = str(path)

    return {
        "output_dir": str(out_dir),
        "reports": written_paths,
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
