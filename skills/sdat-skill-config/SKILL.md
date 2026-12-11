---
name: sdat-skill-config
description: "Use this when the user wants to inspect SDAT's active configuration."
---

## Goal

Show SDAT's active runtime configuration (sanitized, no secrets) — scanner settings, AI provider, project type, agent map, and other YAML-loaded settings.

## Inputs

- None required. Reads the active SDAT config from the default config path or a user-specified `--config` path.

## Steps

1. Call `sdat_config_show` with no arguments (or optional config path) to load and return the active SDAT configuration.
2. Return the sanitized config: scanner names, max files per scan, file size limit, exclude paths, timeouts, max workers, AI provider/model (without API keys), project type, agent IDs, research enabled.

## Outputs

- Sanitized `SDATConfig` dict with all fields except secrets (API keys are never included).
- Summary of active scanners, AI mode (deterministic/enabled), and project type.

## Boundaries

- Never modifies target repository code (zero target mutation).
- Never scans drive roots (`C:\`, `/`).
- Never reads secret files (`.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores).
- Never exposes API keys or credentials — config output is sanitized.

## Safety Rules

- Reject drive roots before any MCP tool invocation.
- Exclude secret files before any read operation.
- Confirm read-only intent before executing config tools.

## Error Handling

- Config file missing → return clear error with expected path.
- Config file malformed → return validation error details.

## Examples

### Should activate

- "Show me SDAT's active configuration."
- "What scanners are enabled?"
- "Is AI enrichment enabled?"

### Should NOT activate

- "Audit my project." (use sdat-skill-audit instead)
- "Scan C:\" (drive root rejected)
- "Read my .env file." (secret file excluded)