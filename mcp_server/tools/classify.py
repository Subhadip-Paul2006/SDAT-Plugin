"""sdat_classify MCP tool — classify project workload type."""

from __future__ import annotations

from mcp_server.safety.guards import sanitize_error, validate_target


def _serialize_language_evidence(le) -> dict:
    return {
        "name": le.name,
        "confidence": le.confidence,
        "file_count": le.file_count,
        "extensions": list(le.extensions),
    }


def _serialize_framework_evidence(fe) -> dict:
    return {
        "name": fe.name,
        "confidence": fe.confidence,
        "version_hint": fe.version_hint,
        "manifest_source": fe.manifest_source,
    }


def handle(arguments: dict) -> dict:
    """Classify the workload type of a target codebase."""
    target = arguments.get("target")
    if not target:
        raise ValueError("Missing required parameter: target")

    target_root = validate_target(target)

    from sdat.classifier import ProjectWorkloadClassifier

    classifier = ProjectWorkloadClassifier(target_root=target_root)
    profile = classifier.classify()

    return {
        "primary_type": profile.primary_type,
        "secondary_types": list(profile.secondary_types),
        "confidence": profile.confidence,
        "languages": [
            _serialize_language_evidence(lang) for lang in profile.languages
        ],
        "frameworks": [_serialize_framework_evidence(f) for f in profile.frameworks],
        "supporting_evidence": list(profile.supporting_evidence),
        "conflicting_evidence": list(profile.conflicting_evidence),
        "source": profile.source,
        "is_user_overridden": profile.is_user_overridden,
        "applicable_agents": list(profile.applicable_agents),
        "scores": dict(profile.scores),
        "manifest_files_analyzed": list(profile.manifest_files_analyzed),
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return sanitize_error(exc)
