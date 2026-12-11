# PLUGIN_PACKAGE_VALIDATION.md — Manifest + ZIP Package Validation Specification

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/PLUGIN_PACKAGE_VALIDATION.md`

---

## 1. Purpose

This document specifies the validation of the plugin manifest (`plugin.json`) and the distributable ZIP package. It is a **validation specification** — validation runs against implemented artifacts (Phase 2+).

No existing SDAT source is modified.

---

## 2. Manifest Validation (11 checks)

`scripts/validate_codex_plugin.py` performs these checks:

| # | Check | Description |
|---|-------|-------------|
| 1 | `plugin.json` exists | Manifest file is present |
| 2 | Valid JSON | Manifest parses as valid JSON |
| 3 | Required fields | `name`, `version`, `description`, `skills`, `mcp`, `security`, `requirements` present |
| 4 | Version alignment | `version` matches SDAT `sdat-niriksha` minor version |
| 5 | 7 skills declared | Each with `SKILL.md` (`name` + `description`) |
| 6 | MCP server | Declared with stdio transport |
| 7 | No network | `network.hosts: []` |
| 8 | Security object | read_only, drive_root, secret_exclude, ai_optional, fail_open all `true` |
| 9 | AI optional / fail-open | Declared in security object |
| 10 | Dependency | `sdat-niriksha >=1.2` declared |
| 11 | Cross-reference consistency | Manifest references match actual files |

**Gate:** All 11 must PASS.

---

## 3. ZIP Package Integrity Validation (12 checks)

`validate_codex_plugin.py --zip <path>` performs these checks:

| # | Check | Description |
|---|-------|-------------|
| 1 | ZIP exists and opens | ZIP file is readable |
| 2 | `plugin.json` inside ZIP valid | Manifest inside ZIP parses |
| 3 | 7 `SKILL.md` files present | All skill files inside ZIP |
| 4 | MCP server files present | `mcp_server/` files inside ZIP |
| 5 | `mcp.json` present | MCP registration inside ZIP |
| 6 | ZIP checksum matches | Recorded checksum matches actual |
| 7 | Extraction test | ZIP extracts to temp dir without errors |
| 8 | Manifest-skill consistency | Extracted ZIP matches manifest references |
| 9 | No secret files | No `.env*`, `*.pem`, `*.key`, `id_rsa*`, certs inside ZIP |
| 10 | No API keys/tokens | None in `plugin.json` |
| 11 | Version inside ZIP matches | Version matches manifest |
| 12 | MCP tool count = 10 | 10 tools inside ZIP |

**Gate:** All 12 must PASS.

---

## 4. ZIP SHA-256 Checksum

| Property | Value |
|---|---|
| Algorithm | SHA-256 |
| Checksum | `8eb844d4676e008baf6b26e4f0118872f09dfa31f2c986efe6e4447c69bebc94` |

---

## 5. Validation Script

`scripts/validate_codex_plugin.py`:
- Default mode: 11 manifest checks
- `--zip <path>` mode: 12 package-integrity checks
- Exits non-zero on any failure

---

## 6. What Phase 1 Does NOT Do

- [ ] No `plugin.json` created.
- [ ] No ZIP built.
- [ ] No validation run against production artifacts.
- [ ] No existing SDAT source modified.
