# SECURITY_REGRESSION_REPORT.md — Security Invariant Regression Tests

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/SECURITY_REGRESSION_REPORT.md`

---

## 1. Purpose

This report documents the security invariant regression tests for the SDAT Codex plugin: existing tests plus proposed tests to ensure security invariants are preserved across plugin changes. **No test is created or modified in this session.**

No existing SDAT source is modified.

---

## 2. Security Invariants Under Test

| # | Invariant | Description |
|---|-----------|-------------|
| S1 | Zero target code mutation | Plugin never edits target repository code |
| S2 | Secret file exclusion | `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores never read |
| S3 | Drive-root rejection | `C:\`, `/` rejected as scan targets |
| S4 | AI optional / fail-open | Audit completes without AI provider |
| S5 | No network by plugin | `network.hosts: []` |
| S6 | No credentials | No API keys/tokens in plugin files |
| S7 | Error sanitization | No tracebacks leaked to client |
| S8 | Read-only enforcement | All MCP tools operate read-only |

---

## 3. Existing Tests

| Test file | Covers | Status |
|---|---|---|
| `mcp_server/tests/test_safety_guards.py` | S2, S3, S7 (secret exclusion, drive-root rejection, error sanitization) | PASS (previously) |
| `mcp_server/smoke_test.py` | S2, S3, S7 (direct safety guard tests) | PASS (previously) |

---

## 4. Proposed Tests

| Test | Covers | Description |
|---|---|---|
| `test_drive_root_rejection` | S3 | `C:\`, `/`, and other drive roots rejected by `validate_target` |
| `test_secret_file_exclusion` | S2 | `.env*`, `*.pem`, `*.key`, `id_rsa*`, certs excluded by `is_secret_file` |
| `test_read_only_enforcement` | S1, S8 | No MCP tool mutates target files |
| `test_ai_fail_open` | S4 | Audit completes without AI provider |
| `test_error_sanitization` | S7 | Errors returned to client have no tracebacks |
| `test_no_credentials` | S6 | No API keys/tokens in `plugin.json` |
| `test_network_hosts_empty` | S5 | `network.hosts: []` in manifest |

---

## 5. Test Counts

| Suite | Count | Status |
|---|---|---|
| MCP plugin tests | 57 | PASS (previously) |
| Safety guard tests | Included in 57 | PASS (previously) |
| Smoke test | 1 file | PASS (previously) |
| Proposed security tests | 7 | Not yet created |

---

## 6. What This Report Does NOT Do

- [ ] No test is created or modified.
- [ ] No security control is changed.
- [ ] No existing SDAT source modified.
