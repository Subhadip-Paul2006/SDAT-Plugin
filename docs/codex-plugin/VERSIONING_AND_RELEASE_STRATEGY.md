# VERSIONING_AND_RELEASE_STRATEGY.md — Version Alignment & Release Strategy

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/VERSIONING_AND_RELEASE_STRATEGY.md`

---

## 1. Purpose

This document defines the versioning and release strategy for the SDAT Codex plugin: how the plugin version aligns with `sdat-niriksha`, the release gates, and what is/not authorized. **No release is created in this session.**

---

## 2. Version Alignment

| Component | Version | Relationship |
|---|---|---|
| `sdat-niriksha` (library) | `1.2` | Dependency (minimum) |
| SDAT Codex plugin | `1.2.0` | Tracks SDAT major.minor; patch for plugin-only changes |

The plugin's major.minor always matches `sdat-niriksha`'s major.minor. Plugin-only changes increment the patch. SDAT library changes that require plugin updates increment the plugin's minor.

---

## 3. Release Gates (Before Any Release)

| # | Gate | Requirement |
|---|------|-------------|
| G1 | Manifest validation 11/11 PASS | [PLUGIN_PACKAGE_VALIDATION.md](PLUGIN_PACKAGE_VALIDATION.md) |
| G2 | ZIP build succeeds | `scripts/build_codex_plugin.py` |
| G3 | ZIP integrity 12/12 PASS | `validate_codex_plugin.py --zip` |
| G4 | ZIP checksum recorded | SHA-256 of ZIP |
| G5 | 57 MCP tests PASS | `pytest mcp_server/tests/` |
| G6 | Smoke test PASS | `mcp_server/smoke_test.py` |
| G7 | Security tests PASS | Drive-root, secret exclude, read-only, fail-open |
| G8 | Ruff lint clean | `ruff check` + `ruff format` |
| G9 | MCP runtime verified | 10 tools + offline operation |
| G10 | Git object format | SHA-256 clone valid |
| G11 | SDAT regression | 837 tests pass (confirm no regression) |
| G12 | CHANGELOG.md | v1.2.0 entry |
| G13 | User authorization | Explicit authorization for any release |

---

## 4. Release Strategy

| Phase | Action | Authorized? |
|---|---|---|
| Phase 1 | Documentation (36 docs) | Yes (this phase) |
| Phase 2 | Implementation (manifest, skills, MCP server, CI) | Planned |
| Phase 3 | Validation & testing | Planned |
| Phase 4 | Release engineering (ZIP, CHANGELOG, runbook) | Planned |
| Phase 4E.3C | Branch + release commit (local only) | **User authorization required** |
| Push / tag / PR / PyPI / OpenAI directory | Not authorized without separate user authorization | **Blocked** |

---

## 5. What Is NOT Authorized

- [ ] No Git tag `v1.2.0` created.
- [ ] No GitHub Release created.
- [ ] No push to remote.
- [ ] No PR opened.
- [ ] No PyPI upload.
- [ ] No OpenAI plugin directory submission.
- [ ] No existing SDAT source modified.

---

## 6. Release Decision Authority

The release decision (tag, release, push, PR, publish) rests entirely with the user. This document only defines the gates; it does not authorize any release action.
