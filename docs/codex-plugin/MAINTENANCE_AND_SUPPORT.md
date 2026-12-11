# MAINTENANCE_AND_SUPPORT.md — Ongoing Maintenance & Support

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/MAINTENANCE_AND_SUPPORT.md`

---

## 1. Purpose

This document describes the ongoing maintenance and support model for the SDAT Codex plugin. **No support channel is activated and no maintenance is performed in this session.**

No existing SDAT source is modified.

---

## 2. Maintenance Responsibilities

| Area | Owner | Frequency |
|---|---|---|
| Plugin manifest (`plugin.json`) | Plugin maintainer | As needed (version bumps) |
| Skills (`skills/*/SKILL.md`) | Plugin maintainer | As needed |
| MCP server (`mcp_server/`) | Plugin maintainer | As needed |
| Safety guards (`mcp_server/safety/guards.py`) | Plugin maintainer | As needed (security-critical) |
| Validation script (`scripts/validate_codex_plugin.py`) | Plugin maintainer | As needed |
| CI workflows (`.github/workflows/`) | Plugin maintainer | As needed |
| Documentation (`docs/codex-plugin/`) | Plugin maintainer | As needed |
| SDAT core (`sdat/`) | SDAT maintainer | Independent (not modified by plugin) |

---

## 3. Support Channels

| Channel | Purpose | Status |
|---|---|---|
| SDAT repository issues | SDAT core bugs | Active (SDAT repo) |
| Plugin issues | Codex plugin bugs | To be established (Phase 2+) |
| Security reports | Security vulnerabilities | Via SDAT security process |
| Documentation | Plugin docs | `docs/codex-plugin/` |

---

## 4. Deprecation Policy

| Scenario | Action |
|---|---|
| SDAT library major version bump | Plugin major.minor realigned; patch reset |
| Plugin no longer needed | Plugin directory removed; no target files affected |
| Security vulnerability in plugin | Safety guards reviewed; patch released |

---

## 5. What This Document Does NOT Do

- [ ] No support channel is activated.
- [ ] No maintenance is performed.
- [ ] No existing SDAT source modified.
