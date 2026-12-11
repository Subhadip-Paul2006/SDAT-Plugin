# MCP_INTEGRATION_SPECIFICATION.md — MCP Server Design for the SDAT Codex Plugin

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/MCP_INTEGRATION_SPECIFICATION.md`

---

## 1. Purpose

This document specifies the MCP (Model Context Protocol) server that exposes SDAT's audit capabilities as callable tools for the Codex plugin. It is a **specification for Phase 2** — no MCP server code is created in Phase 1.

No existing SDAT source is modified.

---

## 2. Transport

**StdioTransport** — JSON-RPC 2.0 over standard input/output.

| Message | Direction | Purpose |
|---|---|---|
| `initialize` | Client → Server | Handshake; declare capabilities |
| `tools/list` | Client → Server | Enumerate available tools |
| `tools/call` | Client → Server | Invoke a tool with parameters |
| (responses) | Server → Client | Results or errors |

The transport loop runs locally; no network is involved, preserving SDAT's offline determinism.

---

## 3. Tool Inventory (10 tools)

| # | Tool | Purpose | SDAT Backing |
|---|------|---------|--------------|
| 1 | `sdat_audit` | Run a full architecture audit | `sdat.audit` / orchestrator |
| 2 | `sdat_scan` | Run a targeted scan | `sdat.scanners` |
| 3 | `sdat_extract_evidence` | Extract concrete AST evidence | `sdat.evidence` |
| 4 | `sdat_evaluate_concepts` | Evaluate concepts against rules | `sdat.rules` / knowledge base |
| 5 | `sdat_render_report` | Render audit reports | `sdat.renderer` |
| 6 | `sdat_run_swarm` | Run the two-tier swarm (F-01…F-20, D-01…D-24, F-99) | `sdat.swarm` |
| 7 | `sdat_ai_enrich` | Optional AI enrichment (fail-open) | `sdat.ai.gateway` |
| 8 | `sdat_classify` | Classify codebase type/frameworks | `sdat.classifier` |
| 9 | `sdat_config_show` | Show SDAT configuration | `sdat.cli` config |
| 10 | `sdat_version` | Show SDAT and plugin versions | `sdat.cli` version |

Each tool has:
- `handle(params) -> dict` — the core implementation
- `handle_safe(params) -> dict` — wraps `handle` with safety guards + error sanitization

Tools are registered in `TOOL_REGISTRY` in `mcp_server/server.py`.

---

## 4. Safety Guards (applied via `handle_safe`)

| Guard | Enforcement |
|---|---|
| Drive-root rejection | `C:\`, `/` rejected as targets (`_is_dangerous_root`) |
| Secret file exclusion | `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores excluded (`is_secret_file`, `filter_secret_files`) |
| Read-only enforcement | No target mutation; SDAT never edits target code |
| AI fail-open | `sdat_ai_enrich` optional; audit completes without AI |
| Error sanitization | `sanitize_error` strips tracebacks before returning to client |

Safety guards live in `mcp_server/safety/guards.py`.

---

## 5. Tool Contract

Each tool declares:
- `name` — tool identifier
- `description` — human-readable purpose
- `inputSchema` — JSON Schema for parameters (typically `{ "type": "object", "properties": { "target": { "type": "string" } }, "required": ["target"] }`)

`handle_safe` is the entry point exposed via `tools/call`; it:
1. Validates the target (drive-root rejection, existence, directory check)
2. Filters secret files
3. Calls `handle`
4. Sanitizes any error before returning

---

## 6. Server Entry Point

`mcp_server/server.py`:
- `TOOL_REGISTRY` — maps 10 tool names to `handle_safe` wrappers
- `main()` — runs the `StdioTransport` JSON-RPC loop
- `_TOOL_DESCRIPTIONS` and `_TOOL_INPUT_SCHEMAS` — tool metadata for `tools/list`

`mcp_server/__init__.py` declares `__version__ = "1.2.0"`.

---

## 7. What Phase 1 Does NOT Do

- [ ] No MCP server code is created.
- [ ] No `mcp_server/` package is created.
- [ ] No tools are registered.
- [ ] No existing SDAT source is modified.
