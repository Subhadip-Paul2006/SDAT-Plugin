---
name: sdat-skill-classify
description: "Use this when the user wants to know what kind of project a codebase is (backend, frontend, ml, etc.)."
---

## Goal

Classify a target codebase's workload type (backend, frontend, ml, fullstack, library, etc.) based on structural evidence from manifests, dependencies, and AST facts.

## Inputs

- `target` (required): Absolute or relative path to the codebase to classify.
- `user_project_type` (optional): Explicit override that supersedes automatic classification.

## Steps

1. Validate the target: reject drive roots (`C:\`, `/`); exclude secret files before any read; confirm read-only intent.
2. Call `sdat_classify` with `target` and optional `user_project_type` to determine the workload category.
3. Return the `ProjectProfile`: primary type, secondary types, confidence, detected languages, frameworks, and supporting evidence.

## Outputs

- `ProjectProfile` dict: primary_type, secondary_types, confidence, languages, frameworks, supporting_evidence, conflicting_evidence, source, applicable_agents, scores, manifest_files_analyzed.

## Boundaries

- Never modifies target repository code (zero target mutation).
- Never scans drive roots (`C:\`, `/`).
- Never reads secret files (`.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores).
- Classification is evidence-based, not inferred from language alone.

## Safety Rules

- Reject drive roots before any MCP tool invocation.
- Exclude secret files before any read operation.
- Confirm read-only intent before executing classify tools.

## Error Handling

- Missing target path → return clear error message.
- Drive root target → reject with explanation.
- Insufficient evidence → returns `UNKNOWN` workload type with explanation.

## Examples

### Should activate

- "What kind of project is ./my-service?"
- "Classify this codebase's workload type."
- "Is this a backend or frontend project?"

### Should NOT activate

- "Audit my project's architecture." (use sdat-skill-audit instead)
- "Scan C:\" (drive root rejected)
- "Read my .env file." (secret file excluded)