# TESTING_AND_VALIDATION_PLAN.md — Skill Activation, MCP Integration & End-to-End Tests

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 3 — Validation & Testing
**Location:** `docs/codex-plugin/TESTING_AND_VALIDATION_PLAN.md`

---

## 1. Purpose

This document specifies the testing and validation plan for the SDAT Codex plugin: skill activation tests, MCP integration tests, and end-to-end audit flow tests. **No test is created or run in this session.**

No existing SDAT source is modified.

---

## 2. Test Categories

| Category | Scope | Count | Gate |
|---|---|---|---|
| Skill activation | 35 cases across 7 skills | 35 | All pass |
| MCP integration | 10 tools × handle/handle_safe | 57 tests | All pass |
| Security regression | Drive-root, secret exclude, read-only, fail-open, sanitize | Included in 57 | All pass |
| End-to-end | Synthetic audit, offline operation | 1 flow | Pass |
| Lint/format | `ruff check` + `ruff format` | 0 issues | Clean |

---

## 3. Skill Activation Tests (35 cases)

See `SKILL_ACTIVATION_EVALUATION.md` for the full 35-case matrix. Each case provides a user query and verifies the correct skill activates.

| Skill | Positive Cases |
|---|---|
| audit | 5 |
| gaps | 5 |
| classify | 5 |
| config | 5 |
| misconfig | 5 |
| scan | 5 |
| version | 5 |
| **Total** | **35** |

---

## 4. MCP Integration Tests (57 tests)

| Test file | Covers |
|---|---|
| `test_server_registration.py` | 10-tool registration in `TOOL_REGISTRY` |
| `test_transport.py` | StdioTransport JSON-RPC loop |
| `test_audit_tool.py` | `sdat_audit` handle/handle_safe |
| `test_scan_tool.py` | `sdat_scan` handle/handle_safe |
| `test_evidence_tool.py` | `sdat_extract_evidence` handle/handle_safe |
| `test_evaluate_tool.py` | `sdat_evaluate_concepts` handle/handle_safe |
| `test_render_tool.py` | `sdat_render_report` handle/handle_safe |
| `test_swarm_tool.py` | `sdat_run_swarm` handle/handle_safe |
| `test_ai_enrich_tool.py` | `sdat_ai_enrich` handle/handle_safe (fail-open) |
| `test_classify_tool.py` | `sdat_classify` handle/handle_safe |
| `test_config_tool.py` | `sdat_config_show` handle/handle_safe |
| `test_version_tool.py` | `sdat_version` handle/handle_safe |
| `test_safety_guards.py` | Safety guard regression |

Plus `mcp_server/smoke_test.py` — safety guards tested directly.

---

## 5. End-to-End Tests

| Test | Description |
|---|---|
| Synthetic audit | Run `sdat_audit` on a synthetic target; verify structured output |
| Offline operation | Verify zero network calls during audit |
| MCP startup | Verify MCP server starts and lists 10 tools |
| `sdat_version` | Verify version output |
| ZIP extraction | Verify ZIP extracts cleanly |

---

## 6. Validation Gates

| Gate | Requirement |
|---|---|
| Manifest validation | 11/11 PASS (`validate_codex_plugin.py`) |
| ZIP integrity | 12/12 PASS (`validate_codex_plugin.py --zip`) |
| MCP tests | 57 PASS (`pytest mcp_server/tests/`) |
| Smoke test | PASS (`mcp_server/smoke_test.py`) |
| Security tests | All PASS |
| Lint/format | `ruff check` 0 issues; `ruff format` no diffs |
| SDAT regression | 837 tests pass (confirm no regression) |

---

## 7. What This Plan Does NOT Do

- [ ] No test is created or run in this session.
- [ ] No existing SDAT test is modified.
- [ ] No existing SDAT source modified.
