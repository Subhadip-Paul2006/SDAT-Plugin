# MANIFEST_SPECIFICATION.md — Plugin Manifest (`plugin.json`) Schema

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/MANIFEST_SPECIFICATION.md`

---

## 1. Purpose

This document specifies the schema for `plugin.json`, the OpenAI Codex plugin manifest for SDAT. It is a **specification for Phase 2** — no `plugin.json` is created in Phase 1.

No existing SDAT file is modified.

---

## 2. Manifest Schema

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Plugin name (e.g. `"sdat-codex-plugin"`) |
| `version` | string | Yes | Semver (e.g. `"1.2.0"`) |
| `description` | string | Yes | Human-readable description |
| `skills` | array | Yes | List of skill declarations |
| `mcp` | object | Yes | MCP server declaration |
| `security` | object | Yes | Security invariants |
| `requirements` | object | Yes | Dependency declarations |
| `network` | object | No | Network access declaration (`hosts: []`) |

---

## 3. Field Details

### `name`

String. The plugin's unique identifier.

### `version`

String. Semantic version. Must track SDAT `sdat-niriksha` minor version (e.g. `1.2.0` for SDAT v1.2).

### `description`

String. Human-readable summary of what the plugin does.

### `skills`

Array of skill declarations. Each entry:

| Field | Type | Required | Description |
|---|---|---|---|
| `id` | string | Yes | Skill ID (e.g. `"audit"`) |
| `name` | string | Yes | Skill name |
| `description` | string | Yes | Skill description (activation trigger) |
| `file` | string | Yes | Path to `SKILL.md` (e.g. `"skills/audit/SKILL.md"`) |

7 skills are declared: `audit`, `gaps`, `classify`, `config`, `misconfig`, `scan`, `version`.

### `mcp`

Object declaring the MCP server:

| Field | Type | Required | Description |
|---|---|---|---|
| `server` | string | Yes | Server identifier (e.g. `"sdat-codex-mcp"`) |
| `command` | string | Yes | Executable (e.g. `"sdat-codex-mcp"`) |
| `args` | array | Yes | CLI args (e.g. `[]`) |
| `transport` | string | Yes | Transport type (`"stdio"`) |

### `security`

Object declaring security invariants:

| Field | Type | Required | Description |
|---|---|---|---|
| `read_only_target` | boolean | Yes | `true` — never mutates target |
| `reject_drive_roots` | boolean | Yes | `true` — reject `C:\`, `/` |
| `exclude_secret_files` | boolean | Yes | `true` — exclude `.env*`, `*.pem`, `*.key`, `id_rsa*`, certs |
| `ai_optional` | boolean | Yes | `true` — AI not required |
| `fail_open` | boolean | Yes | `true` — audit completes without AI |

### `requirements`

Object declaring dependencies:

| Field | Type | Required | Description |
|---|---|---|---|
| `python` | string | Yes | `">=3.10"` |
| `sdat_niriksha` | string | Yes | `">=1.2"` |

### `network`

Object declaring network access:

| Field | Type | Required | Description |
|---|---|---|---|
| `hosts` | array | No | `[]` — no network access |

---

## 4. Example Manifest

```json
{
  "name": "sdat-codex-plugin",
  "version": "1.2.0",
  "description": "SDAT (NIRĪKṢĀ) architecture auditor as an OpenAI Codex plugin",
  "skills": [
    {"id": "audit", "name": "Architecture Audit", "description": "Audit a codebase against canonical system-design rules", "file": "skills/audit/SKILL.md"},
    {"id": "gaps", "name": "Gap Analysis", "description": "Generate an architecture gap report", "file": "skills/gaps/SKILL.md"},
    {"id": "classify", "name": "Codebase Classification", "description": "Classify a codebase's primary type and frameworks", "file": "skills/classify/SKILL.md"},
    {"id": "config", "name": "Config Inspection", "description": "Inspect SDAT configuration", "file": "skills/config/SKILL.md"},
    {"id": "misconfig", "name": "Misconfiguration Detection", "description": "Detect misconfigurations in a codebase", "file": "skills/misconfig/SKILL.md"},
    {"id": "scan", "name": "Targeted Scan", "description": "Run a targeted scan of a codebase", "file": "skills/scan/SKILL.md"},
    {"id": "version", "name": "Version", "description": "Show SDAT and plugin versions", "file": "skills/version/SKILL.md"}
  ],
  "mcp": {
    "server": "sdat-codex-mcp",
    "command": "sdat-codex-mcp",
    "args": [],
    "transport": "stdio"
  },
  "security": {
    "read_only_target": true,
    "reject_drive_roots": true,
    "exclude_secret_files": true,
    "ai_optional": true,
    "fail_open": true
  },
  "requirements": {
    "python": ">=3.10",
    "sdat_niriksha": ">=1.2"
  },
  "network": {
    "hosts": []
  }
}
```

---

## 5. Validation (11 checks)

`scripts/validate_codex_plugin.py` performs these checks:

1. `plugin.json` exists
2. Valid JSON
3. Required fields present (`name`, `version`, `description`, `skills`, `mcp`, `security`, `requirements`)
4. `version` matches SDAT `sdat-niriksha` minor version
5. 7 skills declared, each with `SKILL.md` (`name` + `description`)
6. MCP server declared with stdio transport
7. `network.hosts: []` (no network access)
8. Security object enforces read-only, drive-root rejection, secret exclusion
9. AI optional / fail-open declared
10. `sdat-niriksha >=1.2` dependency declared
11. Manifest cross-references consistent

**Gate:** All 11 must PASS.

---

## 6. What Phase 1 Does NOT Do

- [ ] No `plugin.json` is created.
- [ ] No manifest validation is run against production files.
- [ ] No existing SDAT file is modified.
