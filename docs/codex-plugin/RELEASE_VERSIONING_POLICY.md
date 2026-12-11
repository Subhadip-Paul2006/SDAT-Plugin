# RELEASE_VERSIONING_POLICY.md — Plugin Version Alignment & Bump Procedure

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/RELEASE_VERSIONING_POLICY.md`

---

## 1. Purpose

This document defines the versioning policy for the SDAT Codex plugin: how the plugin version aligns with `sdat-niriksha`, the bump procedure, and pre-release gates. **No version is bumped and no release is created in this session.**

---

## 2. Version Alignment

| Component | Version | Relationship |
|---|---|---|
| `sdat-niriksha` (library) | `1.2` | Dependency (minimum) |
| SDAT Codex plugin | `1.2.0` | Tracks SDAT major.minor; patch for plugin-only changes |

The plugin version's major.minor always matches `sdat-niriksha`'s major.minor. Plugin-only changes increment the patch (e.g. `1.2.0` → `1.2.1`). SDAT library changes that require plugin updates increment the plugin's minor (e.g. `1.2.0` → `1.3.0`).

---

## 3. Declared Versions

| Artifact | Version | Location |
|---|---|---|
| `sdat-niriksha` | `1.2` | `pyproject.toml` (existing, not modified) |
| SDAT Codex plugin | `1.2.0` | `plugin.json` `version` field (Phase 2) |
| `mcp_server/__init__.py` | `__version__ = "1.2.0"` | Phase 2 |

---

## 4. Bump Procedure

| Trigger | Version Change | Example |
|---|---|---|
| Plugin-only change (docs, manifest, skills, MCP server) | Patch bump | `1.2.0` → `1.2.1` |
| SDAT library minor change requiring plugin update | Minor bump | `1.2.0` → `1.3.0` |
| SDAT library major change | Major bump | `1.2.0` → `2.0.0` |

---

## 5. Pre-Release Gates

Before any version bump or release:

| # | Gate | Requirement |
|---|------|-------------|
| V1 | Manifest validation 11/11 PASS | [PLUGIN_PACKAGE_VALIDATION.md](PLUGIN_PACKAGE_VALIDATION.md) |
| V2 | ZIP integrity 12/12 PASS | [PLUGIN_PACKAGE_VALIDATION.md](PLUGIN_PACKAGE_VALIDATION.md) |
| V3 | 57 MCP tests PASS | [TESTING_AND_VALIDATION_PLAN.md](TESTING_AND_VALIDATION_PLAN.md) |
| V4 | Security tests PASS | [SECURITY_REGRESSION_REPORT.md](SECURITY_REGRESSION_REPORT.md) |
| V5 | Ruff lint clean | [GITHUB_ACTIONS_CICD_DESIGN.md](GITHUB_ACTIONS_CICD_DESIGN.md) |
| V6 | User authorization | Explicit authorization for release |

---

## 6. What This Policy Does NOT Do

- [ ] No version is bumped in this session.
- [ ] No release is created.
- [ ] No tag is created.
- [ ] No existing SDAT source modified.
- [ ] No `pyproject.toml` modified.
