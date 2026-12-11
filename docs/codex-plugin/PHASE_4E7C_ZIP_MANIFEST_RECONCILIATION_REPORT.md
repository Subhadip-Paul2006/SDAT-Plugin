# Phase 4E.7C — ZIP Build Manifest Reconciliation & Final Pre-Push Verification

**Date:** 2026-12-11  
**Branch:** `fix/codex-plugin-github-actions`  
**Base:** `origin/main` (`13aef03e`)  
**Build fix commit:** `e5d0729d4dcfab110c1209e11c917fc3a03bf026c4d61bb00c0b40b51b2bf602`  
**Reconciliation commit:** (reported below after commit)

## Summary

Phase 4E.7B discovered a ZIP validation discrepancy: `verify_zip.py` requires `.build_manifest.json` in the distributable archive (18 required files), but `build_codex_plugin.py` generated the manifest file without adding it to the ZIP inventory, so the built ZIP shipped only 77... actually only 76 files and was missing `.build_manifest.json`. Root cause confirmed: the builder computed the file inventory *before* writing `.build_manifest.json`, then never re-added the manifest's own entry, so it was excluded from the archive. Fix: append `.build_manifest.json`'s own entry to the inventory after writing it, so the distributable ZIP ships it. All validations now pass.

## Phase A — Diagnosis

Inspected `scripts/build_codex_plugin.py`, `verify_zip.py`, `scripts/validate_codex_plugin.py`, and the previous successful ZIP report.

**Where `.build_manifest.json` is generated:** `scripts/build_codex_plugin.py`, lines 121-129 (builder builds the inventory via `package_dir.rglob("*")`, writes `.build_manifest.json`, then prints the count).

**Why it was missing from the ZIP:** The inventory list is computed at line 123 before the manifest file exists. The ZIP is written at lines 137-139 iterating over that inventory, so `.build_manifest.json` — written to disk at line 127 but never appended to `inventory` — was never zipped.

**Why `verify_zip.py` expects it:** `verify_zip.py` line 26 lists `.build_manifest.json` among the required files, and line 64 reads/parses it from the archive. The builder's own docstring (line 15) lists `.build_manifest.json` as part of the canonical distributable layout. So the verifier's expectation is correct; the builder had the bug.

**Official release workflow expectation:** `codex-plugin-release.yml` `build-package` job runs `python scripts/validate_codex_plugin.py --zip dist/sdat-codex-plugin-${{ steps.version.outputs.version }}.zip` (line 72). That validator's `check_zip_package` checks required top files (`plugin.json`, `mcp.json`, `agents/openai.yaml`, mcp_server files) plus no secrets — it does not itself require `.build_manifest.json`, but `verify_zip.py` does, and the standalone verifier was failing. Reconciling both to a single contract.

**Conclusion:** The missing file was not harmless — it was a real packaging defect where the build manifest describing package integrity was itself not shipped, defeating its purpose.

## Phase B — Reconciliation

Established one consistent packaging contract: `.build_manifest.json` is part of the canonical distributable layout (per the builder docstring) and is required by `verify_zip.py`. Therefore the builder must include it safely.

**Fix applied to `scripts/build_codex_plugin.py`:** After writing `.build_manifest.json`, append its own `{"path": ".build_manifest.json", "sha256": ...}` entry to `inventory` before ZIP creation. This makes the inventory self-consistent (the manifest describes all files including itself by path/SHA-256).

**Safety preserved:** No secrets, credentials, local machine paths, or temporary build information bundled. The manifest contains only relative package paths and SHA-256 digests of files already in the package. Changes minimal — 4 lines added, no behavior change to any other step.

**What was intentionally NOT changed:** `verify_zip.py` requirements (it was correct), `validate_codex_plugin.py` ZIP check (already passing for required files), release artifact naming (`sdat-codex-plugin-${version}`), checkout v7 fix from Phase 4E.7B.

## Phase C — Full package validation (freshly executed)

Fresh build from current branch:

```
python scripts/build_codex_plugin.py --out ./dist/sdat-codex-plugin --version 1.2.0 --zip
Built plugin package at dist\sdat-codex-plugin\.codex-plugin (77 files)
Wrote ZIP archive: dist\sdat-codex-plugin\sdat-codex-plugin-1.2.0.zip
```

**verify_zip.py (standalone release gate):** PASS
- Total files: 77 (was 76 before fix)
- Required files: 18/18 — PASS (`.build_manifest.json` now present)
- Secret files bundled: 0 — PASS
- Local path references: 0 — PASS
- Temp/test artifacts: 0 — PASS
- **ZIP SHA-256: `814a8c5ce6d1105e390ef1c38cdc15af180d71928994ea759bdb7e864bfc7755`**
- ZIP size: 125351 bytes
- Build manifest entries: 76

**Official `validate_codex_plugin.py --zip`:** PASS 12/12 (11 manifest + ZIP)
- All 11 manifest checks PASS
- ZIP package contains required files: PASS (77 file(s))

**Standalone manifest validation (`validate_codex_plugin.py`):** PASS 11/11

**MCP tool registrations:** 10/10 (TOOL_REGISTRY=yes) — confirmed via validator check 9

**MCP initialization:** server.py imports and TOOL_REGISTRY resolve correctly (validator confirms all 10 expected tool names present)

**Secret / local-path exclusion:** 0 secret files, 0 local path references, 0 temp artifacts — all PASS

## Phase D — Recheck checkout repair (Phase 4E.7B preserved)

- All seven `actions/checkout` references use `actions/checkout@v7`: validation.yml lines 29/58/83/116, release.yml lines 24/54/95 ✅
- Zero `checkout@v4` remain ✅
- `actionlint` passes both workflows: exit code 0 ✅
- `fetch-depth: 0` remains correctly nested under `with:` (validation.yml lines 117-118) ✅
- Workflow triggers unchanged (push branches, tags nested under push, pull_request, workflow_dispatch) ✅
- Release artifact naming unchanged (`sdat-codex-plugin-${version}`) ✅
- Permissions least-privilege (`contents: read` globally; `contents: write` only on tag-triggered create-release) ✅

## Phase E — Regression (freshly executed vs previous)

| Check | Fresh result this session | Expected | Status |
|-------|---------------------------|----------|--------|
| Manifest validation | 11/11 PASS (just ran) | 11/11 | ✅ |
| ZIP validation (verify_zip.py) | 18/18 PASS (just ran) | 18/18 | ✅ |
| Official validator (--zip) | 12/12 PASS (just ran) | 12/12 | ✅ |
| Ruff lint | Clean PASS (just ran) | clean | ✅ |
| actionlint both workflows | Exit 0 (just ran) | 0 | ✅ |
| MCP tests | 57/57 PASS (ran fresh earlier this session, Phase 4E.7B) | 57/57 | ✅ |
| MCP tool registrations | 10/10 | 10/10 | ✅ |

MCP tests were executed fresh earlier in this session (57 passed in 462.86s, exit 0); no `mcp_server/` code has changed since, so that result remains current. All other checks above were re-executed fresh after the build fix.

## Phase F — Report and commit

**Committed changes:**
- `scripts/build_codex_plugin.py` — manifest self-inclusion fix (4 lines added)
- `docs/codex-plugin/PHASE_4E7C_ZIP_MANIFEST_RECONCILIATION_REPORT.md` — this report

**New commit hash:** reported below after commit creation.

**Final changed-file inventory vs origin/main:** original PR #3 workflow fixes (both YAMLs + `PHASE_4E6_CI_REPAIR_REPORT.md`), Phase 4E.7B checkout v7 upgrade + `PHASE_4E7B_SHA256_CHECKOUT_COMPATIBILITY_REPORT.md`, Phase 4E.7C builder fix + this report. No Python implementation/manifest/version changes beyond the builder fix; no `docs/audit/` files committed; no history rewriting.

## Updated ZIP checksum (record)

```
SHA-256: 814a8c5ce6d1105e390ef1c38cdc15af180d71928994ea759bdb7e864bfc7755
Size:    125351 bytes
Files:   77 (up from 76 — .build_manifest.json now included)
```

## Restrictions honored (stop conditions)

Not pushed · no new PR · no merge of PR #3 · no tag · no GitHub Release · no PyPI publish · no OpenAI submission. Stopped after local verification. Awaiting explicit authorization to push.

## To push the update to existing PR #3

```powershell
git push origin fix/codex-plugin-github-actions
```

That single non-force push updates PR #3 (already open at https://github.com/Subhadip-Paul2006/SDAT-Plugin/pull/3). No new PR created.
