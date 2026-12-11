---
name: sdat-skill-misconfig
description: "Use this when the user wants to find misconfigured caching, retries, timeouts, or other fragile patterns."
---

## Goal

Identify misconfigured system-design concepts in a target codebase — concepts with observed evidence but weakness signals — and produce a misconfigurations report.

## Inputs

- `target` (required): Absolute or relative path to the codebase to audit.
- `project_type` (optional): Explicit workload classification override (backend, frontend, ml, etc.).
- `no_ai` (optional, default false): Run in deterministic offline mode without AI enrichment.
- `output_dir` (optional): Directory for generated report files (default: `docs/audit`).

## Steps

1. Validate the target: reject drive roots (`C:\`, `/`); exclude secret files before any read; confirm read-only intent.
2. Call `sdat_classify` to determine the project's workload type (unless `project_type` is explicitly provided).
3. Call `sdat_audit` with `target`, `project_type`, and `no_ai` to run the full deterministic pipeline (decisions include MISCONFIGURED status for concepts with weakness signals).
4. Call `sdat_render_report` to generate `03-misconfigurations.md` (MISCONFIGURED decisions) plus `01-inventory.md` and `02-gaps.md`.
5. Return the misconfigurations report path and a summary of misconfigured concepts organized by category.

## Outputs

- Report files: `03-misconfigurations.md` (primary), `01-inventory.md`, `02-gaps.md`, `index.html`, `telemetry.json`
- Summary: list of misconfigured concepts with file + line + snippet evidence for each weakness.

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

- "Find misconfigured caching, retries, or timeouts in my codebase."
- "Show me fragile patterns in ./my-service."
- "Run SDAT misconfiguration analysis on my project."

### Should NOT activate

- "Fix my caching configuration." (SDAT does not modify code)
- "Scan C:\" (drive root rejected)
- "Read my .env file." (secret file excluded)