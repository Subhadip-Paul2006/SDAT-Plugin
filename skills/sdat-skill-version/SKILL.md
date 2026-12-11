---
name: sdat-skill-version
description: "Use this when the user wants to know the SDAT package version."
---

## Goal

Return the SDAT (NIRĪKṢĀ) package version and related version metadata.

## Inputs

- None required.

## Steps

1. Call `sdat_version` with no arguments to retrieve the SDAT package version.
2. Return the version string and alignment information (plugin version tracks SDAT version).

## Outputs

- Version string (e.g., `1.2` for SDAT, `1.2.0` for the plugin).
- Plugin version alignment note.

## Boundaries

- Never modifies target repository code (zero target mutation).
- Never scans drive roots (`C:\`, `/`).
- Never reads secret files (`.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores).
- Read-only metadata query — no target access required.

## Safety Rules

- Reject drive roots before any MCP tool invocation (not applicable — no target).
- Exclude secret files before any read operation (not applicable — no target).
- Confirm read-only intent before executing version tools.

## Error Handling

- Version unavailable → return clear error message.

## Examples

### Should activate

- "What version of SDAT is installed?"
- "Show me the SDAT package version."
- "Is SDAT v1.2 running?"

### Should NOT activate

- "Audit my project." (use sdat-skill-audit instead)
- "Scan C:\" (drive root rejected)
- "Read my .env file." (secret file excluded)