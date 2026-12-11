# SECURITY_AND_PRIVACY.md — Security Invariants for the SDAT Codex Plugin

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/SECURITY_AND_PRIVACY.md`

---

## 1. Purpose

This document specifies the security invariants that the SDAT Codex plugin must preserve. These invariants are derived from SDAT's existing security controls and must be enforced in every phase of plugin implementation. **No security control is modified in Phase 1.**

No existing SDAT source is modified.

---

## 2. Security Invariants

| # | Invariant | Enforcement | Location |
|---|-----------|-------------|----------|
| S1 | Zero target code mutation | Plugin never edits, patches, refactors, or deletes target repository code | SDAT core principle |
| S2 | Secret file exclusion | `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores never read | `is_secret_file()`, `filter_secret_files()` |
| S3 | Drive-root rejection | `C:\`, `/` rejected as scan targets | `_is_dangerous_root()`, `validate_target()` |
| S4 | AI optional / fail-open | AI enrichment via `sdat/ai/gateway.py` only; audit completes without AI | `sdat_ai_enrich` tool |
| S5 | No network by plugin | `network.hosts: []` — plugin claims no network access | `plugin.json` |
| S6 | No credentials | No API keys/tokens in `plugin.json`, `register.ts`, or `hooks.json` | Manifest review |
| S7 | Error sanitization | `sanitize_error` strips tracebacks before returning to client | `mcp_server/safety/guards.py` |
| S8 | Read-only enforcement | All MCP tools operate read-only on targets | `handle_safe` wrappers |

---

## 3. Safety Guard Implementation

The safety guards live in `mcp_server/safety/guards.py`:

- `_is_dangerous_root(path)` — rejects `C:\`, `/`, and other drive roots
- `validate_target(path)` — validates target existence, directory check, drive-root rejection, secret file exclusion
- `is_secret_file(path)` — checks `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores
- `filter_secret_files(files)` — filters out secret files from a list
- `sanitize_error(error)` — strips tracebacks and sensitive details

Each MCP tool's `handle_safe` wrapper applies these guards before calling `handle`.

---

## 4. AI Enrichment

- AI enrichment is **optional** — never required for an audit
- AI interactions pass through `sdat/ai/gateway.py` only (invariant 2 from AGENTS.md)
- AI fails open — audit completes without an AI provider
- No API keys/tokens embedded in plugin manifest or code

---

## 5. What Phase 1 Does NOT Do

- [ ] No security control is created or modified.
- [ ] No `mcp_server/safety/guards.py` created.
- [ ] No existing SDAT source modified.
- [ ] No credentials added to any file.
