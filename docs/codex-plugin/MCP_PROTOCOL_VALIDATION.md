# MCP_PROTOCOL_VALIDATION.md — Stdio JSON-RPC Protocol + 10-Tool Contract Validation

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/MCP_PROTOCOL_VALIDATION.md`

---

## 1. Purpose

This document specifies the validation of the MCP stdio JSON-RPC protocol and the 10-tool contract for the SDAT Codex plugin. It is a **validation specification** — validation runs against the implemented MCP server (Phase 2+).

No existing SDAT source is modified.

---

## 2. Protocol Contract

The `StdioTransport` implements JSON-RPC 2.0 over stdio:

| Method | Direction | Description |
|---|---|---|
| `initialize` | Client → Server | Handshake; server returns capabilities |
| `tools/list` | Client → Server | Server returns the 10 tools with descriptions + input schemas |
| `tools/call` | Client → Server | Client invokes a tool; server returns result or error |

**Transport properties:**
- Local stdio only — no network
- One JSON-RPC message per line
- Responses correlate to requests by `id`

---

## 3. 10-Tool Contract

Each of the 10 tools must:

1. Be registered in `TOOL_REGISTRY` (mapping name → `handle_safe`)
2. Appear in `tools/list` response with `name`, `description`, `inputSchema`
3. Respond to `tools/call` with the correct `name`
4. Return a `dict` result (not raise unhandled exceptions)
5. Apply safety guards via `handle_safe` before `handle`
6. Sanitize errors via `sanitize_error` (no tracebacks leaked)

| # | Tool | inputSchema (typical) |
|---|------|----------------------|
| 1 | `sdat_audit` | `{ "type": "object", "properties": { "target": { "type": "string" } }, "required": ["target"] }` |
| 2 | `sdat_scan` | same |
| 3 | `sdat_extract_evidence` | same |
| 4 | `sdat_evaluate_concepts` | same |
| 5 | `sdat_render_report` | same |
| 6 | `sdat_run_swarm` | same |
| 7 | `sdat_ai_enrich` | same (optional; fail-open) |
| 8 | `sdat_classify` | same |
| 9 | `sdat_config_show` | same |
| 10 | `sdat_version` | `{ "type": "object", "properties": {} }` (no target required) |

---

## 4. Validation Tests (`mcp_server/tests/`)

| Test file | Covers | Test count |
|---|---|---|
| `test_server_registration.py` | 10-tool registration in `TOOL_REGISTRY` | — |
| `test_transport.py` | StdioTransport JSON-RPC loop (initialize, tools/list, tools/call) | — |
| `test_audit_tool.py` | `sdat_audit` handle/handle_safe | — |
| `test_scan_tool.py` | `sdat_scan` handle/handle_safe | — |
| `test_evidence_tool.py` | `sdat_extract_evidence` handle/handle_safe | — |
| `test_evaluate_tool.py` | `sdat_evaluate_concepts` handle/handle_safe | — |
| `test_render_tool.py` | `sdat_render_report` handle/handle_safe | — |
| `test_swarm_tool.py` | `sdat_run_swarm` handle/handle_safe | — |
| `test_ai_enrich_tool.py` | `sdat_ai_enrich` handle/handle_safe (fail-open) | — |
| `test_classify_tool.py` | `sdat_classify` handle/handle_safe | — |
| `test_config_tool.py` | `sdat_config_show` handle/handle_safe | — |
| `test_version_tool.py` | `sdat_version` handle/handle_safe | — |
| `test_safety_guards.py` | Safety guard regression | — |

Total: **57 tests** (all must PASS).

Plus `mcp_server/smoke_test.py` — safety guards tested directly.

---

## 5. Validation Criteria

| Criterion | Requirement |
|---|---|
| V1 | `tools/list` returns exactly 10 tools |
| V2 | Each tool has `name`, `description`, `inputSchema` |
| V3 | Each tool responds to `tools/call` with matching `name` |
| V4 | `handle_safe` applies safety guards before `handle` |
| V5 | Errors are sanitized (no tracebacks) |
| V6 | Drive-root targets (`C:\`, `/`) are rejected |
| V7 | Secret files are excluded |
| V8 | `sdat_ai_enrich` is optional / fail-open |
| V9 | All 57 MCP tests PASS |
| V10 | Smoke test PASS |

---

## 6. What Phase 1 Does NOT Do

- [ ] No MCP server is implemented.
- [ ] No validation tests are run against production code.
- [ ] No existing SDAT source is modified.
