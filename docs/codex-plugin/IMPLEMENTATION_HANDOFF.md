# IMPLEMENTATION_HANDOFF.md — What Phase 2 Implementers Need

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/IMPLEMENTATION_HANDOFF.md`

---

## 1. Purpose

This document summarizes everything a Phase 2 implementer needs to build the SDAT Codex plugin: file inventory, interfaces, key decisions, open questions, and the Phase 1 restrictions that must be respected. It is a handoff artifact — Phase 1 produces only documentation; Phase 2 produces code.

---

## 2. File Inventory (to be created in Phase 2)

| Path | Purpose | Spec |
|---|---|---|
| `plugin.json` | Plugin manifest | [MANIFEST_SPECIFICATION.md](MANIFEST_SPECIFICATION.md) |
| `mcp.json` | MCP registration | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| `agents/openai.yaml` | OpenAI skill declarations | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| `skills/audit/SKILL.md` | Audit workflow skill | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| `skills/gaps/SKILL.md` | Gaps analysis skill | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| `skills/classify/SKILL.md` | Classification skill | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| `skills/config/SKILL.md` | Config inspection skill | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| `skills/misconfig/SKILL.md` | Misconfiguration skill | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| `skills/scan/SKILL.md` | Scan skill | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| `skills/version/SKILL.md` | Version skill | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| `mcp_server/__init__.py` | MCP server package | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| `mcp_server/server.py` | MCP server entry point | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| `mcp_server/safety/guards.py` | Safety guards | [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) |
| `mcp_server/transport/stdio.py` | Stdio JSON-RPC transport | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| `mcp_server/tools/{audit,scan,evidence,evaluate,render,swarm,ai_enrich,classify,config,version}.py` | 10 MCP tools | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| `mcp_server/smoke_test.py` | Safety guard smoke test | [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) |
| `mcp_server/tests/*.py` | 57 MCP tests | [TESTING_AND_VALIDATION_PLAN.md](TESTING_AND_VALIDATION_PLAN.md) |
| `scripts/build_codex_plugin.py` | ZIP package build | [PLUGIN_PACKAGE_VALIDATION.md](PLUGIN_PACKAGE_VALIDATION.md) |
| `scripts/validate_codex_plugin.py` | Manifest + ZIP validation | [PLUGIN_PACKAGE_VALIDATION.md](PLUGIN_PACKAGE_VALIDATION.md) |
| `.github/workflows/codex-plugin-validation.yml` | CI validation | [GITHUB_ACTIONS_CICD_DESIGN.md](GITHUB_ACTIONS_CICD_DESIGN.md) |
| `.github/workflows/codex-plugin-release.yml` | CI release (human-gated) | [GITHUB_ACTIONS_RELEASE_DESIGN.md](GITHUB_ACTIONS_RELEASE_DESIGN.md) |
| `CHANGELOG.md` | Plugin changelog (Keep a Changelog) | [RELEASE_VERSIONING_POLICY.md](RELEASE_VERSIONING_POLICY.md) |

No file under `sdat/` is created or modified.

---

## 3. Key Interfaces

| Interface | Contract | Spec |
|---|---|---|
| `SwarmAgent` protocol | `agent_id`, `agent_name`, `run(project_context) -> dict` | SDAT core |
| MCP tool | `handle(params) -> dict` / `handle_safe(params) -> dict` | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| Safety guard | `validate_target(path)`, `is_secret_file(path)`, `sanitize_error(err)` | [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) |
| StdioTransport | JSON-RPC loop: initialize, tools/list, tools/call | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| Skill | `SKILL.md` with `name` + `description` frontmatter | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |

---

## 4. Key Decisions (from Phase 1)

| Decision | Value | Source |
|---|---|---|
| Architecture | Skills-first + local stdio MCP server | [ARCHITECTURE_DECISION.md](ARCHITECTURE_DECISION.md) |
| Skill count | 7 skills | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| MCP tool count | 10 tools | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| Transport | Stdio (local, offline) | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| Plugin version | 1.2.0 (tracks SDAT 1.2) | [VERSIONING_AND_RELEASE_STRATEGY.md](VERSIONING_AND_RELEASE_STRATEGY.md) |
| Distribution | Desktop-only / local (Phase 1); public directory TBD | [DISTRIBUTION_AND_PUBLISHING_GUIDE.md](DISTRIBUTION_AND_PUBLISHING_GUIDE.md) |
| Security | Read-only, drive-root reject, secret exclude, AI optional/fail-open | [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) |
| CI gates | 11/11 manifest, 12/12 ZIP, 57 MCP tests, ruff clean | [GITHUB_ACTIONS_CICD_DESIGN.md](GITHUB_ACTIONS_CICD_DESIGN.md) |

---

## 5. Open Questions

| Question | Owner | Notes |
|---|---|---|
| Public OpenAI directory submission vs desktop-only? | User / release manager | Not decided in Phase 1 |
| Separate PyPI package for the plugin? | User / maintainer | If desired, `sdat-niriksha >=1.2` dependency |
| Exact `marketplace.json` path and format? | Implementer | See `GITHUB_MARKETPLACE_DESIGN.md` |
| Who approves tag/release/publish? | User | Human-gated only |

---

## 6. Phase 1 Restrictions (Must Be Respected)

- Do not modify existing SDAT source under `sdat/`.
- All new files must remain inside `docs/codex-plugin/` (Phase 1) or the Phase 2 file inventory above (Phase 2).
- Do not modify `pyproject.toml`, existing tests, existing GitHub Actions workflows, or existing security controls.
- Do not publish, create releases/tags, push commits, open PRs, or merge branches without explicit user authorization.
- AI enrichment must pass through `sdat/ai/gateway.py` only and remain optional / fail-open.
- Zero target code mutation; secret files and drive roots are excluded.

---

## 7. Recommended Phase 2 Order

1. Create `plugin.json` + `mcp.json` + `agents/openai.yaml` (manifest layer)
2. Create MCP server (`mcp_server/`) with 10 tools + safety guards + stdio transport
3. Create 7 `SKILL.md` files
4. Create `scripts/build_codex_plugin.py` + `scripts/validate_codex_plugin.py`
5. Add CI workflows (validation + release, human-gated)
6. Run all validations + tests + security + lint
7. Create `CHANGELOG.md`
8. Present release decision to user (no tag/release/publish without authorization)
