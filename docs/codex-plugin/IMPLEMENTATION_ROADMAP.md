# IMPLEMENTATION_ROADMAP.md — Phased Implementation Plan

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/IMPLEMENTATION_ROADMAP.md`

---

## 1. Purpose

This document lays out the phased implementation roadmap for turning SDAT (NIRĪKṢĀ) into an OpenAI Codex-compatible plugin. Each phase has a goal, dependencies, deliverables, and success criteria. Phase 1 is documentation-only; no code is written in Phase 1.

---

## 2. Phase Overview

| Phase | Goal | Status | Key Deliverable |
|---|---|---|---|
| **Phase 1** | Documentation & architecture preparation | Complete (this phase) | 36 docs under `docs/codex-plugin/` |
| **Phase 2** | Implementation: manifest, skills, MCP server, CI | Planned | `plugin.json`, `mcp.json`, skills, MCP server, CI |
| **Phase 3** | Validation & testing | Planned | 11/11 manifest, 12/12 ZIP, 57 MCP tests, security, lint |
| **Phase 4** | Release engineering & automated distribution | Planned | ZIP build, integrity, CHANGELOG, release runbook |
| **Phase 4E.3C** | SHA-256 migration & release commit | Planned | Branch + commit (no push/PR without authorization) |

---

## 3. Phase 1 — Documentation & Architecture Preparation (Complete)

**Goal:** Produce complete, implementation-ready documentation explaining how SDAT becomes a Codex plugin.

**Dependencies:** None (reads existing SDAT docs only).

**Deliverables:** 36 documents under `docs/codex-plugin/` (see `DOCUMENTATION_INDEX.md`).

**Success criteria:**
- All 36 docs written and cross-referenced.
- Architecture decision recorded (skills-first + local stdio MCP server).
- Security invariants preserved (read-only, drive-root reject, secret exclude, AI optional/fail-open).
- No existing SDAT source modified.

**Restrictions:** No `plugin.json`, no skills, no MCP server, no PyPI changes, no releases/tags, no push/PR.

---

## 4. Phase 2 — Implementation (Planned)

**Goal:** Create the production plugin artifacts.

**Dependencies:** Phase 1 complete; user approval of architecture decision.

**Deliverables:**
- `plugin.json` (manifest v1.2.0)
- `mcp.json` (MCP registration, stdio)
- `agents/openai.yaml` (OpenAI skill declarations)
- 7 `skills/*/SKILL.md` files
- `mcp_server/` package (10 tools, safety guards, stdio transport)
- `mcp_server/smoke_test.py`
- `mcp_server/tests/` (57 tests)
- `scripts/build_codex_plugin.py`
- `scripts/validate_codex_plugin.py`

**Success criteria:**
- Manifest passes 11/11 validation.
- MCP server registers 10 tools.
- Safety guards enforce read-only, drive-root rejection, secret exclusion, fail-open AI.
- All 57 MCP tests pass.
- `ruff check` + `ruff format` clean on new files.
- No existing SDAT source modified.

---

## 5. Phase 3 — Validation & Testing (Planned)

**Goal:** Verify the plugin end-to-end.

**Dependencies:** Phase 2 complete.

**Deliverables:**
- CI workflow `.github/workflows/codex-plugin-validation.yml`
- Validation gate results (11/11 manifest, 12/12 ZIP)
- MCP test results (57 tests)
- Security regression results
- Lint/format results
- Local Codex install + runtime activation test (then cleanup)

**Success criteria:**
- All CI gates PASS.
- SDAT regression suite still passes (837 tests) — confirm no regression.
- Security invariants preserved.
- Local install verified and cleaned up.

---

## 6. Phase 4 — Release Engineering & Automated Distribution (Planned)

**Goal:** Prepare for distribution; do not publish without authorization.

**Dependencies:** Phase 3 complete.

**Deliverables:**
- CI workflow `.github/workflows/codex-plugin-release.yml` (human-gated, additive)
- Distributable ZIP package built + integrity-validated
- `CHANGELOG.md` with v1.2.0 entry
- Release runbook (`RELEASE_RUNBOOK.md`)
- Distribution readiness assessment (`DISTRIBUTION_READINESS.md`)

**Success criteria:**
- ZIP builds and passes 12/12 integrity checks.
- All release-readiness criteria (R1–R12) resolved or documented.
- No publish, no tag, no release, no PyPI upload, no OpenAI directory submission without explicit user authorization.

---

## 7. Phase 4E.3C — SHA-256 Migration & Release Commit (Planned)

**Goal:** Final migration of plugin release files into the SHA-256 clone, create branch + release commit, write migration report.

**Dependencies:** Phase 4 complete; explicit user authorization for this phase.

**Deliverables:**
- Branch `release/sdat-codex-plugin-v1.2.0` from SHA-256 main
- Release commit: `feat(codex): prepare SDAT plugin v1.2.0 release`
- `docs/codex-plugin/PHASE_4E3C_SHA256_MIGRATION_REPORT.md`

**Constraints (verbatim):**
- Zero target code mutation.
- Secret files excluded; drive roots rejected.
- AI only through `sdat/ai/gateway.py`, fail-open.
- Do NOT merge/tag/GitHub Release/PyPI/OpenAI/Phase 5.
- Do NOT push or open PR without separate authorization.
- Preserve original SHA-1 repo and commit `54592a6e66493928f8ed41cf1cd941e936658f48` as archival source.

**Stop point:** Work stops before push/PR awaiting renewed explicit authorization.

---

## 8. Cross-Phase Constraints (Apply to All Phases)

| Constraint | Description |
|---|---|
| Zero target code mutation | SDAT never edits/patches/refactors/deletes target repository code |
| Secret file exclusion | `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores never read |
| Drive-root rejection | `C:\`, `/` rejected as targets |
| AI fail-open | AI enrichment via `sdat/ai/gateway.py` only, optional |
| No credentials | No API keys/tokens in `plugin.json`, `register.ts`, or `hooks.json` |
| `network.hosts: []` | Plugin claims no network access |
| No push/PR without authorization | Release commit is local only until user authorizes |

---

## 9. Success Definition

The SDAT Codex plugin is complete when:
- Phase 1–4 documentation and implementation artifacts exist and pass all gates.
- The plugin installs locally and runs audits deterministically offline.
- Security invariants are preserved throughout.
- A release commit exists on branch `release/sdat-codex-plugin-v1.2.0` (local only).
- The user has explicitly authorized any push, tag, release, or publish.
