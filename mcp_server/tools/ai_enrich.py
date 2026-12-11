"""sdat_ai_enrich MCP tool — optional AI enrichment of audit findings (fail-open)."""


def handle(arguments: dict) -> dict:
    """Enrich findings with AI reasoning. Fail-open: returns empty enrichment if AI unavailable."""
    findings_json = arguments.get("findings")
    if not findings_json:
        raise ValueError("Missing required parameter: findings")

    import json

    from sdat.ai.config import AIConfig

    from sdat.ai.gateway import AIGateway

    provider_override = arguments.get("provider")

    findings = json.loads(findings_json)

    # Build AI config (fail-open: NoneProvider if no provider configured)
    ai_config = AIConfig.from_env()
    if provider_override:
        from dataclasses import replace
        ai_config = replace(ai_config, provider=provider_override)

    gateway = AIGateway(config=ai_config)

    # Construct enrichment prompt from findings
    prompt = (
        "You are an architecture auditor. Given the following SDAT audit findings, "
        "produce an executive summary and remediation recommendations.\n\n"
        f"Findings: {json.dumps(findings, indent=2)}\n\n"
        "Return a concise executive summary and list of remediation items."
    )

    summary = gateway.complete(
        prompt=prompt,
        system_prompt="You are an expert software architect analyzing SDAT audit findings.",
        fallback="",
    )

    return {
        "available": ai_config.is_available,
        "provider": ai_config.provider,
        "model": ai_config.model or "none",
        "executive_summary": summary,
        "execution_mode": (
            "Live Inference" if ai_config.is_available and summary
            else "Deterministic Fallback"
        ),
        "error": None,
    }


def handle_safe(arguments: dict) -> dict:
    """Wrapper that catches exceptions and returns sanitized errors (fail-open)."""
    try:
        return handle(arguments)
    except Exception as exc:  # noqa: BLE001
        return {
            "available": False,
            "provider": "none",
            "model": "none",
            "executive_summary": "",
            "execution_mode": "Deterministic Fallback",
            "error": str(exc),
        }
