# PLUGIN_STRUCTURE.md — Proposed Directory Layout & File Inventory

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/PLUGIN_STRUCTURE.md`

---

## 1. Purpose

This document specifies the proposed directory layout and file inventory for the SDAT Codex plugin. It is a **specification for Phase 2** — no files are created in Phase 1.

No existing SDAT source is modified.

---

## 2. Proposed Directory Layout

```
sdat-plugin/                          (plugin root; loaded via claude --plugin-dir ./sdat-plugin)
├── plugin.json                       (plugin manifest v1.2.0)
├── mcp.json                          (MCP server registration)
├── CLAUDE.md                         (plugin-specific Claude Code instructions)
├── agents/
│   └── openai.yaml                   (OpenAI skill declarations)
├── .agents/
│   └── plugins/
│       └── marketplace.json          (GitHub-hosted marketplace index)
├── skills/
│   ├── audit/
│   │   └── SKILL.md                  (architecture audit workflow)
│   ├── gaps/
│   │   └── SKILL.md                  (gap analysis workflow)
│   ├── classify/
│   │   └── SKILL.md                  (codebase classification)
│   ├── config/
│   │   └── SKILL.md                  (config inspection)
│   ├── misconfig/
│   │   └── SKILL.md                  (misconfiguration detection)
│   ├── scan/
│   │   └── SKILL.md                  (targeted scan)
│   └── version/
│       └── SKILL.md                  (version display)
├── mcp_server/
│   ├── __init__.py                   (__version__ = "1.2.0")
│   ├── server.py                     (TOOL_REGISTRY, main(), StdioTransport loop)
│   ├── safety/
│   │   ├── __init__.py               (exports guards)
│   │   └── guards.py                 (drive-root, secret exclude, read-only, fail-open, sanitize)
│   ├── transport/
│   │   └── stdio.py                  (JSON-RPC stdio loop, tool descriptions, input schemas)
│   ├── tools/
│   │   ├── audit.py                  (sdat_audit: handle + handle_safe)
│   │   ├── scan.py                   (sdat_scan: handle + handle_safe)
│   │   ├── evidence.py               (sdat_extract_evidence: handle + handle_safe)
│   │   ├── evaluate.py               (sdat_evaluate_concepts: handle + handle_safe)
│   │   ├── render.py                 (sdat_render_report: handle + handle_safe)
│   │   ├── swarm.py                  (sdat_run_swarm: handle + handle_safe)
│   │   ├── ai_enrich.py              (sdat_ai_enrich: handle + handle_safe, fail-open)
│   │   ├── classify.py               (sdat_classify: handle + handle_safe)
│   │   ├── config.py                 (sdat_config_show: handle + handle_safe)
│   │   └── version.py                (sdat_version: handle + handle_safe)
│   ├── smoke_test.py                 (safety guard smoke test)
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py
│       ├── test_safety_guards.py
│       ├── test_version_tool.py
│       ├── test_config_tool.py
│       ├── test_render_tool.py
│       ├── test_server_registration.py
│       ├── test_transport.py
│       ├── test_evaluate_tool.py
│       ├── test_evidence_tool.py
│       ├── test_scan_tool.py
│       ├── test_audit_tool.py
│       ├── test_ai_enrich_tool.py
│       └── test_classify_tool.py
├── scripts/
│   ├── build_codex_plugin.py         (ZIP package build)
│   └── validate_codex_plugin.py      (11 manifest + 12 ZIP integrity checks)
├── .github/
│   └── workflows/
│       ├── codex-plugin-validation.yml   (CI: validate + build + integrity + tests + lint)
│       └── codex-plugin-release.yml      (CI: human-gated release, additive, no publish)
├── README.md                         (plugin readme)
├── CHANGELOG.md                      (plugin changelog, Keep a Changelog)
└── docs/
    └── codex-plugin/                 (this documentation directory; 36 files)
```

**Note:** The `docs/codex-plugin/` directory lives at the SDAT repo root, not inside `sdat-plugin/`.

---

## 3. File Ownership

| File/Directory | Owns | Phase Created |
|---|---|---|
| `plugin.json` | Manifest layer | Phase 2 |
| `mcp.json` | MCP registration | Phase 2 |
| `agents/openai.yaml` | OpenAI skill declarations | Phase 2 |
| `skills/*/SKILL.md` | Skill definitions | Phase 2 |
| `mcp_server/` | MCP server (10 tools + guards + transport) | Phase 2 |
| `mcp_server/smoke_test.py` | Safety guard smoke test | Phase 2 |
| `mcp_server/tests/` | 57 MCP tests | Phase 2 |
| `scripts/build_codex_plugin.py` | ZIP build | Phase 2 |
| `scripts/validate_codex_plugin.py` | Validation | Phase 2 |
| `.github/workflows/codex-plugin-validation.yml` | CI validation | Phase 2 |
| `.github/workflows/codex-plugin-release.yml` | CI release (human-gated) | Phase 4 |
| `CHANGELOG.md` | Changelog | Phase 4 |
| `docs/codex-plugin/` (36 files) | Documentation | Phase 1 |

No file under `sdat/` is created or modified.

---

## 4. What Phase 1 Does NOT Do

- [ ] No `plugin.json` created.
- [ ] No `mcp.json` created.
- [ ] No `SKILL.md` files created.
- [ ] No `mcp_server/` package created.
- [ ] No scripts created.
- [ ] No CI workflows created.
- [ ] No existing SDAT source modified.
