# GITHUB_ACTIONS_CICD_DESIGN.md — CI Pipeline Design for Plugin Validation, Testing & Publishing

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/GITHUB_ACTIONS_CICD_DESIGN.md`

---

## 1. Purpose

This document designs the CI pipeline for the SDAT Codex plugin: validation, testing, and publishing gates. It is a **specification for Phase 2** — no GitHub Actions workflows are created or modified in Phase 1.

No existing SDAT `.github/workflows/` files are modified.

---

## 2. CI Pipeline Overview

| Stage | Trigger | Artifact | Gate |
|---|---|---|---|
| **Plugin validation** | PR / push to plugin-related paths | `plugin.json` schema validation, `SKILL.md` frontmatter check | 11/11 PASS required |
| **Plugin build** | PR / push to plugin-related paths | ZIP package via `scripts/build_codex_plugin.py` | Build succeeds |
| **Package integrity** | PR / push to plugin-related paths | `validate_codex_plugin.py --zip <path>` | 12/12 PASS required |
| **MCP tests** | PR / push to plugin-related paths | `pytest mcp_server/tests/` | 57 tests PASS |
| **Security tests** | PR / push to plugin-related paths | Safety guard regression (drive-root, secret exclusion, read-only, fail-open) | All PASS |
| **Lint/format** | PR / push to plugin-related paths | `ruff check sdat/ tests/`, `ruff format sdat/ tests/` | Clean |
| **Publishing** | Manual / tag push | Not authorized in Phase 1 | **Blocked** |

---

## 3. Plugin Validation Stage

Runs `scripts/validate_codex_plugin.py` (11 checks):

1. `plugin.json` exists
2. Valid JSON manifest
3. Required fields present (`name`, `version`, `description`, `skills`, `mcp`, `security`, `requirements`)
4. `version` matches SDAT `sdat-niriksha` minor version
5. 7 skills declared, each with `SKILL.md` (`name` + `description`)
6. MCP server declared with stdio transport
7. `network.hosts: []` (no network access)
8. Security object enforces read-only, drive-root rejection, secret exclusion
9. AI optional / fail-open declared
10. `sdat-niriksha >=1.2` dependency declared
11. Manifest cross-references consistent

**Gate:** All 11 must PASS before any downstream stage.

---

## 4. Plugin Build Stage

Builds the distributable ZIP package:

```powershell
python scripts/build_codex_plugin.py --zip codex-plugin-sdat-v1.2.0.zip
```

The ZIP contains: `plugin.json`, `mcp.json`, `skills/`, `mcp_server/`, `scripts/`, plus README/CHANGELOG.

**Gate:** Build must succeed; ZIP checksum recorded.

---

## 5. Package Integrity Stage

Runs `validate_codex_plugin.py --zip <path>` (12 checks):

1. ZIP exists and opens
2. `plugin.json` inside ZIP valid
3. All 7 `SKILL.md` files present inside ZIP
4. MCP server files present inside ZIP
5. `mcp.json` present inside ZIP
6. ZIP checksum matches recorded value
7. Extraction test: ZIP extracts to a temp dir without errors
8. Manifest-skill file consistency inside extracted ZIP
9. No secret files (`.env*`, `*.pem`, `*.key`, `id_rsa*`) inside ZIP
10. No API keys/tokens in `plugin.json`
11. Version inside ZIP matches manifest
12. MCP tool count = 10 inside ZIP

**Gate:** All 12 must PASS before the package artifact is considered releasable.

---

## 6. MCP Tests Stage

Runs the 57-test MCP server suite:

```powershell
python -m pytest mcp_server/tests/ -v
```

Categories:
- `test_safety_guards.py` — drive-root rejection, secret exclusion, read-only enforcement
- `test_version_tool.py` — `sdat_version` tool
- `test_config_tool.py` — `sdat_config_show` tool
- `test_render_tool.py` — `sdat_render_report` tool
- `test_server_registration.py` — 10-tool registration
- `test_transport.py` — StdioTransport JSON-RPC loop
- `test_evaluate_tool.py` — `sdat_evaluate_concepts` tool
- `test_evidence_tool.py` — `sdat_extract_evidence` tool
- `test_scan_tool.py` — `sdat_scan` tool
- `test_audit_tool.py` — `sdat_audit` tool
- `test_ai_enrich_tool.py` — `sdat_ai_enrich` tool
- `test_classify_tool.py` — `sdat_classify` tool

Plus `mcp_server/smoke_test.py` — safety guards tested directly.

**Gate:** All 57 tests PASS; smoke test PASS.

---

## 7. Security Tests Stage

Safety guard regression:
- Drive-root rejection (`C:\`, `/`)
- Secret file exclusion (`.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores)
- Read-only enforcement (no target mutation)
- AI fail-open (audit completes without AI provider)
- Error sanitization (no tracebacks leaked)

**Gate:** All security tests PASS.

---

## 8. Lint / Format Stage

```powershell
python -m ruff check sdat/ tests/
python -m ruff format sdat/ tests/
```

**Gate:** `ruff check` reports 0 issues; `ruff format` reports no diffs.

---

## 9. Publishing Stage (Blocked in Phase 1)

Publishing to the OpenAI plugin directory, creating a Git tag `v1.2.0`, cutting a GitHub Release, or uploading to PyPI are **not authorized in Phase 1**. No CI publishing step is created.

If publishing is desired in Phase 2, it must be:
- Human-gated (manual approval, no auto-deploy)
- Preceded by all validation/build/integrity/test/security/lint stages PASS
- Accompanied by explicit user authorization

---

## 10. What Phase 1 Does NOT Do

- [ ] No `.github/workflows/` file is created or modified.
- [ ] No publishing step is created.
- [ ] No tag or release automation is created.
- [ ] No existing SDAT CI workflows are changed.

The design above is **proposed for Phase 2 implementation**, documented here for review before any CI file is written.
