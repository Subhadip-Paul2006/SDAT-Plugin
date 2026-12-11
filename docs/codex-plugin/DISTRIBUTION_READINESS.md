# DISTRIBUTION_READINESS.md — SDAT Codex Plugin Distribution Readiness

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/DISTRIBUTION_READINESS.md`
**Date:** 2026-12-10
**Status:** Readiness assessment — no distribution performed, no package published

---

## 1. Purpose

This document assesses whether the SDAT Codex plugin package is ready for distribution (desktop-only / local marketplace mode). It consolidates the release-readiness findings, lists what must be true before a package may be distributed, and records the current verdict. **No package is distributed or published in this session.**

---

## 2. Readiness Criteria

| # | Criterion | Required for | Status |
|---|---|---|---|
| R1 | `plugin.json` conforms to official Codex manifest schema | All distribution | PASS (11/11 validation) |
| R2 | `mcp.json` present with `mcpServers` stdio declaration | All distribution | PASS |
| R3 | 7 skills, each with `SKILL.md` (`name` + `description`) | All distribution | PASS |
| R4 | MCP server: 10 tools + safety guards + stdio transport | All distribution | PASS (57 tests, ruff clean) |
| R5 | `scripts/validate_codex_plugin.py` → 11/11 PASS | All distribution | PASS |
| R6 | CI validation workflow present (`.github/workflows/codex-plugin-validation.yml`) | All distribution | PASS |
| R7 | Local Codex install + runtime activation verified | All distribution | PASS (test session, then cleaned up) |
| R8 | Security invariants enforced (read-only, drive-root, secret exclusion, AI optional, fail-open) | All distribution | PASS |
| R9 | Git object-format integrity (git commands function) | Tagging / release | **BLOCKED** (B1) |
| R10 | SDAT regression suite passes unchanged (837 tests) | Tagging / release | **UNRESOLVED** (B2) |
| R11 | Distributable ZIP built + package-integrity validated (`--zip`) | ZIP distribution | **NOT BUILT** (B3) |
| R12 | Plugin `CHANGELOG.md` with v1.2.0 entry | Release | **NOT CREATED** (B4) |

---

## 3. Open Blockers (Distribution Blocking)

| ID | Blocker | Impact | Resolution |
|---|---|---|---|
| B1 | `.git/config` has `repositoryformatversion = 0` with `extensions.objectFormat = sha1` — git CLI rejects all operations | Prevents `git status`/`branch`/remote checks and any tag/commit/push | Remove `[extensions] objectFormat = sha1` block from `.git/config`; verify git works |
| B2 | SDAT regression count discrepancy 837 vs 831; full `pytest tests/` times out in this env | Cannot confirm baseline still passes | Run `python -m pytest tests/ -v` in a clean terminal; reconcile count |
| B3 | No distributable ZIP package built; `--zip` package-integrity validation not run | No installable package artifact | Run `scripts/build_codex_plugin.py`, then `validate_codex_plugin.py --zip <path>` |
| B4 | No plugin `CHANGELOG.md` | Release notes missing | Create `CHANGELOG.md` (Keep a Changelog) with v1.2.0 entry |

B1–B4 are tracked in `PHASE_4_RELEASE_READINESS_AUDIT.md` and `RELEASE_RUNBOOK.md`.

---

## 4. What Is Ready for Distribution

The plugin package contents (manifest, MCP registration, 7 skills, MCP server, validation script, CI workflow) are complete and verified. A local install was verified in Phase 3 and then cleaned up. Security invariants are preserved.

A **desktop-only / local distribution** may proceed once B1–B4 are resolved and the package is built + integrity-validated.

---

## 5. What Is NOT Ready / Not Authorized

- **Public OpenAI plugin directory submission:** NOT performed. Readiness assessed separately in `OPENAI_DIRECTORY_SUBMISSION_READINESS.md`; submission requires explicit user authorization.
- **PyPI publish:** NOT performed (constraint).
- **Git tag `v1.2.0` / GitHub Release:** NOT created (constraint).
- **Git-ref marketplace install:** designed but not activated (no `ref` install performed).

---

## 6. Distribution Verdict

**Status: NOT ready for distribution.**

- Ready: manifest, MCP registration, skills, MCP server, validation, CI, local install test, security invariants.
- Blocked: B1 (git object format), B2 (SDAT regression), B3 (no ZIP), B4 (no CHANGELOG).

**Next step:** Resolve B1–B4 per `RELEASE_RUNBOOK.md`, build + integrity-validate the ZIP, then present the distribution decision to the user. No distribution artifacts are created or published in this session.

---

## 7. Files Touched / Created

| File | Action | Reason |
|---|---|---|
| `docs/codex-plugin/DISTRIBUTION_READINESS.md` | Created | This readiness assessment |

No existing SDAT source, `pyproject.toml`, or GitHub Actions workflows was or will be modified.
