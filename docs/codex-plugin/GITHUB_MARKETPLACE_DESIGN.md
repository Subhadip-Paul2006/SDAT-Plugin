# GITHUB_MARKETPLACE_DESIGN.md — GitHub-Hosted Codex Marketplace Design

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/GITHUB_MARKETPLACE_DESIGN.md`

---

## 1. Purpose

This document designs a **GitHub-hosted Codex marketplace** for the SDAT Codex plugin: a canonical package directory, a `marketplace.json` index, package validation, package-integrity checks, and an install path. It is **designed but not activated** — no marketplace install is performed, no `ref` install is set up, and no GitHub Release is created.

No existing SDAT source, packaging, or workflows are modified.

---

## 2. Marketplace Design

### Canonical package directory

A dedicated directory (e.g. `packages/codex-plugin-sdat/`) holds versioned plugin packages:

```
packages/codex-plugin-sdat/
  v1.2.0/
    plugin.json
    mcp.json
    skills/
    mcp_server/
    scripts/
    README.md
    CHANGELOG.md
```

Each version is a self-contained plugin package consumable by Codex.

### `marketplace.json`

An index file at the repo root (`.agents/plugins/marketplace.json` or a canonical path) listing available versions:

```json
{
  "plugin": "sdat-codex-plugin",
  "versions": [
    {
      "version": "1.2.0",
      "package_url": "packages/codex-plugin-sdat/v1.2.0/plugin.json",
      "checksum_sha256": "...",
      "released": "2026-12-10"
    }
  ],
  "default": "1.2.0"
}
```

### Validation

Each listed package must pass:
- `validate_codex_plugin.py` → 11/11 manifest checks
- `validate_codex_plugin.py --zip` → 12/12 package-integrity checks (if distributed as ZIP)
- ZIP checksum matches `marketplace.json` entry

### Install

Users install via the plugin directory path or a git ref (designed only; no `ref` install performed):

```powershell
# Designed, not activated
claude --plugin-dir ./packages/codex-plugin-sdat/v1.2.0
```

---

## 3. What Is NOT Done

- [ ] No `marketplace.json` created
- [ ] No `packages/` directory created
- [ ] No `ref` install performed
- [ ] No GitHub Release created
- [ ] No existing SDAT workflow modified
- [ ] No existing source modified

---

## 4. Relationship to Distribution Channels

This is the **GitHub-hosted** variant of the "desktop-only / local" distribution channel described in `DISTRIBUTION_AND_PUBLISHING_GUIDE.md`. It is an alternative to the public OpenAI plugin directory and to PyPI.

---

## 5. Release Gate

A version may be added to the marketplace only after:
- All validation + build + integrity gates pass (see `GITHUB_ACTIONS_RELEASE_DESIGN.md`)
- Explicit user authorization

---

## 6. Files Touched / Created

| File | Action | Reason |
|---|---|---|
| `.agents/plugins/marketplace.json` | NOT created (designed only) | Index not activated |
| `packages/codex-plugin-sdat/` | NOT created (designed only) | Package dir not created |

No existing file is modified.
