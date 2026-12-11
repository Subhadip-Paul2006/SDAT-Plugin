---
name: sdat-skill-audit
description: "Use this when the user wants a deterministic architecture audit of a codebase — to discover implemented patterns, missing resilience concepts, misconfigurations, and generate remediation guidance."
---

## Goal

Audit a target codebase's system-design architecture using SDAT (NIRĪKṢĀ), producing implemented/missing/misconfigured decisions with concrete file + line + snippet evidence.

## Inputs

- `target` (required): Absolute or relative path to the codebase to audit.
- `project_type` (optional): Explicit workload classification override (backend, frontend, ml, etc.).
- `no_ai` (optional, default false): Run in deterministic offline mode without AI enrichment.
- `output_dir` (optional): Directory for generated report files (default: `docs/audit`).

## Steps

1. Validate the target: reject drive roots (`C:\`, `/`); exclude secret files (`.env*`, `*.pem`, `*.key`, `id_rsa*`, certs); confirm read-only intent.
2. Call `sdat_classify` to determine the project's workload type (unless `project_type` is explicitly provided).
3. Call `sdat_audit` with `target`, `project_type`, and `no_ai` to run the full deterministic pipeline.
4. Call `sdat_render_report` to generate `01-inventory.md`, `02-gaps.md`, `03-misconfigurations.md`, `index.html`, `telemetry.json`.
5. If `no_ai` is false and an AI provider is available, call `sdat_ai_enrich` for executive summary + remediation cards (fail-open to deterministic if unavailable).
6. Return report file paths and a summary of implemented/missing/misconfigured counts.

## Outputs

- Report files: `01-inventory.md`, `02-gaps.md`, `03-misconfigurations.md`, `04-remediation.md`, `index.html`, `telemetry.json`
- Summary: counts of implemented, missing, misconfigured, and unknown decisions.

## Boundaries

- Never modifies target repository code (zero target mutation).
- Never scans drive roots (`C:\`, `/`).
- Never reads secret files (`.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores).
- AI is optional; the audit completes in deterministic mode without any AI provider.

## Safety Rules

- Reject drive roots before any MCP tool invocation.
- Exclude secret files before any read operation.
- Confirm read-only intent before executing audit tools.
- If AI provider fails or is unconfigured, fall back to deterministic mode (fail-open).

## Error Handling

- Missing target path → return clear error message.
- Drive root target → reject with explanation.
- No scanners enabled for target language → return "no supported scanners" with list of enabled languages.
- AI enrichment failure → continue with deterministic reports only.

## Examples

### Should activate

- "Audit my project's architecture for missing circuit breakers and caching TTL."
- "Run SDAT on ./my-service and show me the gaps report."
- "What resilience patterns are missing from this codebase?"

### Should NOT activate

- "Fix my code to add circuit breakers." (SDAT does not modify code)
- "Scan C:\ for all Python files." (drive root rejected)
- "Read my .env file for database credentials." (secret file excluded)