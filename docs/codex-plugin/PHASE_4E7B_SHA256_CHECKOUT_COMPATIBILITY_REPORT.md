# Phase 4E.7B — SHA-256 Repository Checkout Compatibility Repair

**Date:** 2026-12-11
**Scope:** Upgrade `actions/checkout` from v4 to v7 in both GitHub Actions workflows so checkout works on this SHA-256–object repository. No plugin functionality, manifest, or version changes.

## Summary

PR #3 (branch `fix/codex-plugin-github-actions`, head `41d794ab536a95537b3702eab09080e7d77b205dcefdb8e90a2e0ded99f8de39`) is OPEN against `main`. Both of its GitHub Actions workflows fail at the `actions/checkout@v4` step, which prevents every subsequent setup/install/validation/test/lint step from running. The root cause is confirmed SHA-256 Git object-ID incompatibility with the older checkout action. This change upgrades all 7 `actions/checkout@v4` references to `actions/checkout@v7`. It is committed locally only — **not pushed** — pending explicit authorization.

## Actual failure logs and job IDs

Repository `Subhadip-Paul2006/SDAT-Plugin`, PR #3 runs:

- **SDAT Codex Plugin Validation** — run `48777841134`
  - https://github.com/Subhadip-Paul2006/SDAT-Plugin/actions/runs/48777841134
  - Jobs (all fail): Plugin Manifest & Package Validation, Plugin Unit Tests (3.10/3.11/3.12/3.13), Plugin Lint & Format, SDAT Source Regression (3.10/3.11/3.12/3.13), Codex Plugin Gate
  - Job IDs (examples): job `149958245314` (Plugin Manifest & Package Validation), job `149958245740` (Plugin Lint & Format), job `149958624893` (Codex Plugin Gate)
- **Codex Plugin Release** — run `48777841035`
  - https://github.com/Subhadip-Paul2006/SDAT-Plugin/actions/runs/48777841035
  - Job `validate` — job `149958237346` — fail
  - Jobs `build-package`, `create-release` — skipping (not a tag/workflow_dispatch push)

**Checkout error (from job logs):**

```
fatal: couldn't find remote ref f6b18d457305abd4e01c34a622dfc642ee34b8ac3b0b1624d21f4314616f4ca1
```

Because checkout fails first, no later step executes.

## Root-cause explanation

- This repository uses **SHA-256 Git object IDs** (repo object format `sha256`), rather than the default SHA-1.
- `actions/checkout@v4` (built on older checkout logic) cannot correctly initialize/fetch a SHA-256 repository, so the checkout step aborts at the git fetch above.
- Upstream `actions/checkout` fixed SHA-256 repository initialization in **v6.0.3**; **v7.0.1** is the latest release at the time of this repair.
- The previously repaired YAML semantics (`fetch-depth` nesting, `tags:` trigger placement, artifact naming) are correct — they were simply never reachable because checkout failed first. This change addresses the checkout layer only.

## Checkout version changes

All `actions/checkout@v4` references upgraded to `actions/checkout@v7`:

| File | Lines | Count |
|------|-------|-------|
| `.github/workflows/codex-plugin-validation.yml` | 29, 58, 83, 116 | 4 |
| `.github/workflows/codex-plugin-release.yml` | 24, 54, 95 | 3 |
| **Total** | | **7** |

Preserved behavior:
- Normal default PR checkout behavior (no `ref:` override introduced; still tests the PR merge commit as before).
- `fetch-depth: 0` on the SDAT regression job remains nested under `with:` (validation.yml lines 117–118).
- No `GIT_DEFAULT_HASH` workaround added (v7 handles SHA-256 directly).
- Triggers and permissions unchanged (least-privilege: `contents: read` globally, `contents: write` only on the tag-triggered create-release job).
- Release artifact naming unchanged (`sdat-codex-plugin-${version}`), and tag-triggering remains nested under `push:`.
- No publishing behavior added.

## Local validation results

| Check | Result |
|-------|--------|
| `actionlint v1.7.12` on both workflows | Exit 0, no findings ✅ |
| YAML syntax validation | Valid (actionlint parses both files) ✅ |
| Manifest validation (`scripts/validate_codex_plugin.py`) | PASS 11/11 ✅ |
| MCP test suite (`pytest mcp_server/tests/`) | 57 passed (exit 0) ✅ |
| Ruff lint (`ruff check mcp_server/ scripts/validate_codex_plugin.py`) | Clean (exit 0) ✅ |
| ZIP validation (`verify_zip.py`) | ⚠️ See remaining risks below |
| All checkout refs consistent (v7 only, zero v4 remaining) | Verified by grep ✅ |
| No publishing behavior introduced | Confirmed (only the `uses:` version strings changed) ✅ |

## Full commit hash

This report is committed together with the workflow changes as a new commit on `fix/codex-plugin-github-actions` (on top of PR #3 head `41d794ab536a95537b3702eab09080e7d77b205dcefdb8e90a2e0ded99f8de39`; base `origin/main` = `13aef03e355e2ff022776baceb11829bf7a06749105e47a4362fa8c062dff426`). No existing commits were amended or rewritten. The new commit hash is reported to the author in the Phase 4E.7B completion message.

## Final changed-file inventory

Committed in this repair (intended set):
- `.github/workflows/codex-plugin-validation.yml` (4× checkout v4→v7)
- `.github/workflows/codex-plugin-release.yml` (3× checkout v4→v7)
- `docs/codex-plugin/PHASE_4E7B_SHA256_CHECKOUT_COMPATIBILITY_REPORT.md` (this report)

Branch total vs `origin/main` after this commit: the original PR #3 files (both workflows [incl. prior YAML fixes], `docs/codex-plugin/PHASE_4E6_CI_REPAIR_REPORT.md`) plus this Phase 4E.7B report. No Python implementation, no `plugin.json`/manifest, no version files, and no `docs/audit/` files are committed.

## Remaining risks

1. **CI confirmation pending.** The fix is locally validated only. It must be confirmed on GitHub by pushing this commit to update PR #3 and observing both workflows pass. (Not pushed per stop conditions.)
2. **ZIP archive verifier discrepancy.** `verify_zip.py` currently reports the locally built `dist/sdat-codex-plugin/sdat-codex-plugin-1.2.0.zip` as missing `.build_manifest.json` (17/18 required files; secret/local-path/temp checks pass). This is a pre-existing build-archive/verification inconsistency unrelated to the workflow checkout changes (no Python/build code was modified here). It should be investigated separately; it does not affect the CI checkout repair, and the release workflow's `validate_codex_plugin.py --zip` step will exercise the built archive in CI after checkout succeeds.
3. **`actions/checkout@v7` availability.** v7.0.1 is the latest release; if the runner environment cannot resolve the v7 major tag it will surface immediately on the next CI run. Fallback if needed: pin to a SHA-256–compatible 6.x (≥ v6.0.3).
4. **No tag/release behavior exercised.** `build-package` and `create-release` remain tag/workflow_dispatch-gated and were not run; they require the normal push/tag flow to validate end-to-end (out of scope for this repair).

## Restrictions honored

Not pushed · no new PR · no merge of PR #3 · no tag · no GitHub Release · no PyPI publish · no OpenAI submission. Stopped after the local commit; awaiting explicit authorization to push.
