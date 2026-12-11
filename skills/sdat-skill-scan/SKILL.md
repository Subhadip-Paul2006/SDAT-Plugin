---
name: sdat-skill-scan
description: "Use this when the user wants to extract raw evidence facts (imports, calls, configs) from a codebase."
---

## Goal

Extract raw Common Evidence Model (CEM) evidence facts from a target codebase — imports, calls, config keys, framework markers, and other structural observations — grouped by concept.

## Inputs

- `target` (required): Absolute or relative path to the codebase to scan.
- `language` (optional): Filter to a specific language scanner (python, typescript, go, rust, c_cpp, php, java, ruby, swift, dart).

## Steps

1. Validate the target: reject drive roots (`C:\`, `/`); exclude secret files before any read; confirm read-only intent.
2. Call `sdat_scan` with `target` and optional `language` to extract AST evidence facts from the codebase.
3. Call `sdat_extract_evidence` with `target` to bundle facts into Common Evidence Model bundles grouped by concept.
4. Return the extracted facts and bundles, organized by concept ID, with file + line + snippet for each fact.

## Outputs

- List of `EvidenceFact` dicts (kind, subject, language, file_path, line_range, snippet, etc.).
- List of `EvidenceBundle` dicts grouped by concept_id (facts, peer_patterns, literature_findings).
- Summary: total facts extracted, concepts identified, languages detected.

## Boundaries

- Never modifies target repository code (zero target mutation).
- Never scans drive roots (`C:\`, `/`).
- Never reads secret files (`.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores).
- Extraction only — no architectural verdicts or decisions are produced.

## Safety Rules

- Reject drive roots before any MCP tool invocation.
- Exclude secret files before any read operation.
- Confirm read-only intent before executing scan tools.

## Error Handling

- Missing target path → return clear error message.
- Drive root target → reject with explanation.
- No scanners enabled for target language → return empty evidence with list of enabled languages.
- Secret file encountered → excluded before read, noted in output.

## Examples

### Should activate

- "Extract all evidence facts from ./my-service."
- "Scan this codebase for imports and calls."
- "What libraries and frameworks does this project use?"

### Should NOT activate

- "Audit my project's architecture." (use sdat-skill-audit instead)
- "Scan C:\" (drive root rejected)
- "Read my .env file." (secret file excluded)