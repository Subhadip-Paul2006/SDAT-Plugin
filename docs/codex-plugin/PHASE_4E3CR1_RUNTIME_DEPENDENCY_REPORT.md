# PHASE_4E3CR1_RUNTIME_DEPENDENCY_REPORT.md — Phase 4E.3C-R1 Runtime Dependency Alignment & MCP Test Repair

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4E.3C-R1 — Runtime Dependency Alignment, MCP Test Repair & Release Validation
**Location:** `docs/codex-plugin/PHASE_4E3CR1_RUNTIME_DEPENDENCY_REPORT.md`
**Branch:** `release/sdat-codex-plugin-v1.2.0` (SHA-256 clone at `D:\sdatsha256-clone`)

---

## 1. Purpose

This report documents Phase 4E.3C-R1: resolution of runtime dependency failures that blocked the SDAT Codex Plugin v1.2.0 release. The MCP test suite showed 33 passed / 24 failed (all failures traced to `No module named 'sdat.ai.config'`, `No module named 'sdat.scanners.base'`, etc.), and Ruff reported 5 import-sorting errors. All issues are resolved: **57/57 MCP tests pass, Ruff passes clean, 12/12 validation checks pass**, the ZIP package builds and validates, and all 10 MCP tools work against the intended sdat-niriksha 1.2 runtime.

**No tag, release, push, PR, PyPI upload, or OpenAI directory submission is created.** Work stops here awaiting renewed explicit authorization.

---

## 2. Root Cause

The local SDAT clone at `D:\sdatsha256-clone` contains an **incomplete** `sdat/` package (missing core modules: `ai/config.py`, `classifier/classifier.py`, `scanners/base.py`, `renderer/renderer.py`, `swarm/orchestrator.py`, `swarm/registry.py`, etc.). The intended runtime is **sdat-niriksha 1.2 installed via PyPI at site-packages**.

Because Python puts `cwd`/`repo root` (`D:\sdatsha256-clone`, as `""` on `sys.path`) **before** site-packages, `import sdat` resolved to the incomplete local clone, causing `ModuleNotFoundError` for every MCP tool that imports sdat submodules. pytest compounds this by inserting the repo root at `sys.path[0]`.

---

## 3. Fix Applied

**File modified:** `mcp_server/__init__.py`

Added a `sys.path` guard that runs once when any `mcp_server.*` module is imported — before any tool module's sdat imports execute:

1. Removes `D:\sdatsha256-clone` (repo root) and `""` (cwd) from `sys.path`.
2. Inserts `site-packages` at `sys.path[0]` so `import sdat` resolves to sdat-niriksha 1.2.
3. Pre-imports `sdat` from site-packages and caches it in `sys.modules`, guarding against any code path that re-inserts the repo root into `sys.path` between `__init__` and tool `handle()` execution.

The guard is marked `# noqa: E402` since the site-packages path must be inserted before downstream sdat imports. All tool imports in `server.py` and `conftest.py` already carry `# noqa: E402` for the same reason.

**Supporting fixes (previously applied):**
- `mcp_server/tools/ai_enrich.py`, `evaluate.py`, `swarm.py` — import sorting fixed by `ruff check --fix` (I001).
- `mcp_server/server.py` — `# noqa: E402` on tool imports following the sys.path fix.
- `scripts/e2e_runner.py` — `# noqa: E402` on forwarding import.

---

## 4. ZIP Package

| Property | Value |
|---|---|
| Location | `dist/sdat-codex-plugin/sdat-codex-plugin-1.2.0.zip` |
| SHA-256 checksum | `24ee560fa70e8319959758846b28e46e7763160c75ff697403d0740f1f191f2e` |
| Files in package | 75 |
| Required files present | `plugin.json`, `mcp.json`, `agents/openai.yaml`, `mcp_server/server.py`, `mcp_server/safety/guards.py`, `mcp_server/transport/stdio.py` |
| Secret files bundled | NONE (`.env`, `.pem`, `.key`, `id_rsa`, etc. excluded) |
| Extraction test | PASS — extracted to temp dir, all files intact |
| sdat resolution from extracted tree | Resolves to installed site-packages sdat-niriksha 1.2 (not the extracted incomplete tree) |
| mcp_server version from extracted tree | 1.2.0 |

---

## 5. Validation Results

| Check | Result | Details |
|---|---|---|
| Manifest validation | 11/11 PASS | `scripts/validate_codex_plugin.py` |
| ZIP package integrity | 12/12 PASS | `validate_codex_plugin.py --zip <path>` |
| ZIP SHA-256 checksum | Recorded | `24ee560f...191f2e` |
| ZIP extraction test | PASS | Extracted to temp dir without errors |
| MCP tests | **57/57 PASS** | `mcp_server/tests/` (13 test files) |
| Ruff lint | Clean (0 errors) | `ruff check mcp_server/` |
| MCP tools registered | 10/10 | `TOOL_REGISTRY` in `server.py` |
| MCP protocol | 9/9 transport tests PASS | `test_transport.py` |
| Safety guards | PASS | Drive-root rejection, secret-file exclusion, error sanitization |
| Runtime dependency | PASS | `sdat` resolves to site-packages sdat-niriksha 1.2 |

**MCP test breakdown (57 passed, 0 failed):**
- `test_ai_enrich_tool.py`: 3/3
- `test_audit_tool.py`: 7/7
- `test_classify_tool.py`: 3/3
- `test_config_tool.py`: 4/4
- `test_evaluate_tool.py`: 4/4
- `test_evidence_tool.py`: 4/4
- `test_render_tool.py`: 5/5
- `test_safety_guards.py`: 10/10
- `test_scan_tool.py`: 4/4
- `test_server_registration.py`: 2/2
- `test_transport.py`: 9/9
- `test_version_tool.py`: 2/2

---

## 6. Security Invariant Compliance

| Invariant | Status |
|---|---|
| Zero target code mutation | Preserved — no target repository modified |
| Secret file exclusion | Enforced — `is_secret_file`, `filter_secret_files` in `safety/guards.py` |
| Drive-root rejection | Enforced — `_is_dangerous_root`, `validate_target` in `safety/guards.py` |
| AI optional / fail-open | Declared — AI enrichment strictly additive, fails open via `sdat/ai/gateway.py` |
| No network by plugin | Declared — `plugin.json` declares `network.hosts: []` |
| No credentials | None in `plugin.json`, `mcp.json`, or hooks |
| Error sanitization | Implemented — `sanitize_error` in `safety/guards.py` |
| No mandatory runtime AI dependency | Preserved — core audit path is 100% deterministic offline |

---

## 7. Files Modified in This Phase

| File | Change |
|---|---|
| `mcp_server/__init__.py` | Added sys.path guard + pre-import of `sdat` from site-packages |

No SDAT core logic was modified. No tests were weakened. No mocks were used. No modules were hidden.

---

## 8. Stop Point (Verbatim Constraint)

**Work stops here.** No Git tag `v1.2.0`, no GitHub Release, no push to remote, no PR opened, no PyPI upload, no OpenAI plugin directory submission, no Phase 5 work. No SHA-256 release commit is created. Renewed explicit user authorization is required before any of the above.

---

## 9. What Phase 4E.3C-R1 Does NOT Do

- [ ] No Git tag `v1.2.0` created.
- [ ] No GitHub Release created.
- [ ] No push to remote.
- [ ] No PR opened.
- [ ] No PyPI upload.
- [ ] No OpenAI plugin directory submission.
- [ ] No Phase 5 work.
- [ ] No existing SDAT source modified.
- [ ] No SHA-256 release commit created.

---

## 10. Next Step

Present this report to the user and await renewed explicit authorization before proceeding with release commit, push, tag, release, or PR.
