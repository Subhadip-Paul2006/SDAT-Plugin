# OFFICIAL_REQUIREMENTS.md — Official OpenAI Codex Plugin Requirements

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/OFFICIAL_REQUIREMENTS.md`

---

## 1. Purpose

This document consolidates the official OpenAI Codex plugin requirements that the SDAT Codex plugin must satisfy. It is a **reference for Phase 2 implementation** — no requirements are implemented in Phase 1.

Sources: OpenAI Codex plugin documentation (skills concept, build skills, manifest format, MCP integration, publishing).

No existing SDAT source is modified.

---

## 2. Core Requirements

| # | Requirement | Description | Spec |
|---|---|---|---|
| R1 | Plugin manifest | `plugin.json` with required fields | [MANIFEST_SPECIFICATION.md](MANIFEST_SPECIFICATION.md) |
| R2 | Skills | `SKILL.md` files with `name` + `description` frontmatter | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| R3 | MCP server | Exposes SDAT tools via stdio JSON-RPC | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| R4 | 10 MCP tools | `sdat_audit`, `sdat_scan`, `sdat_extract_evidence`, `sdat_evaluate_concepts`, `sdat_render_report`, `sdat_run_swarm`, `sdat_ai_enrich`, `sdat_classify`, `sdat_config_show`, `sdat_version` | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| R5 | Transport | Stdio (local, offline) | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| R6 | Security invariants | Read-only, drive-root reject, secret exclude, AI optional/fail-open | [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) |
| R7 | No credentials | No API keys/tokens in `plugin.json`, `register.ts`, or `hooks.json` | [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) |
| R8 | Network | `network.hosts: []` (no network access claimed by plugin) | [MANIFEST_SPECIFICATION.md](MANIFEST_SPECIFICATION.md) |
| R9 | Version alignment | Plugin version tracks SDAT `sdat-niriksha` minor version | [VERSIONING_AND_RELEASE_STRATEGY.md](VERSIONING_AND_RELEASE_STRATEGY.md) |
| R10 | Validation | 11/11 manifest checks + 12/12 ZIP integrity checks | [PLUGIN_PACKAGE_VALIDATION.md](PLUGIN_PACKAGE_VALIDATION.md) |
| R11 | Testing | 57 MCP tests + security + lint all PASS | [TESTING_AND_VALIDATION_PLAN.md](TESTING_AND_VALIDATION_PLAN.md) |

---

## 3. Skill Requirements (per OpenAI)

Each `SKILL.md` must have:
- `name` (frontmatter) — skill name
- `description` (frontmatter) — activation trigger / "when to consider this skill"
- Body — instructions for the model on how to use the skill

7 skills required: `audit`, `gaps`, `classify`, `config`, `misconfig`, `scan`, `version`.

---

## 4. MCP Requirements (per OpenAI)

- Server declares itself via `mcp.json` (`mcpServers` with stdio transport)
- 10 tools registered, each with name, description, input schema
- Tools/call returns structured results
- Errors are sanitized (no tracebacks leaked to client)

---

## 5. Publishing Requirements (if pursuing public directory)

| # | Requirement |
|---|---|
| P1 | `plugin.json` conforms to official schema |
| P2 | 7 skills with valid `SKILL.md` files |
| P3 | MCP server with 10 tools + stdio transport |
| P4 | Security review passed (no credentials, no network, fail-open AI) |
| P5 | Version aligned with SDAT `sdat-niriksha` |
| P6 | Human-gated release (no auto-deploy) |

**Note:** Publishing to the OpenAI plugin directory is NOT performed in Phase 1 and requires explicit user authorization.

---

## 6. What Phase 1 Does NOT Do

- [ ] No `plugin.json` created.
- [ ] No `SKILL.md` files created.
- [ ] No MCP server implemented.
- [ ] No publishing performed.
- [ ] No existing SDAT source modified.
