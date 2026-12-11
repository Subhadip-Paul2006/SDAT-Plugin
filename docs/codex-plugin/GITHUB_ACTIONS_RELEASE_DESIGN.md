# GITHUB_ACTIONS_RELEASE_DESIGN.md — Additive Release Workflow Design (Human-Gated, No Publish)

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/GITHUB_ACTIONS_RELEASE_DESIGN.md`

---

## 1. Purpose

This document designs an **additive** GitHub Actions workflow `.github/workflows/codex-plugin-release.yml` that validates and builds the SDAT Codex plugin package, gated behind a human-approved tag push. It does **not** publish, tag, create GitHub Releases, upload to PyPI, or merge anything. **No workflow file is created in Phase 1; no existing workflow is modified.**

---

## 2. Design Principles

| Principle | How it's reflected |
|---|---|
| Additive only | New workflow file; no existing workflow touched |
| Human-gated | `create-release` job runs only on tag push (`v*.*`); no auto-deploy |
| No publish | No OpenAI directory submission, no PyPI upload, no GitHub Release creation |
| No merge/PR | Workflow never merges branches or opens PRs |
| Verification first | validate + build-package jobs must pass before release job |
| Fail-safe | On failure, stops and reports; nothing is released |

---

## 3. Workflow Structure (`codex-plugin-release.yml`)

```yaml
name: codex-plugin-release

on:
  push:
    tags:
      - 'v*.*'

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - checkout
      - setup-python
      - run: python scripts/validate_codex_plugin.py   # 11 checks
  build-package:
    needs: validate
    runs-on: ubuntu-latest
    steps:
      - checkout
      - setup-python
      - run: python scripts/build_codex_plugin.py --zip codex-plugin-sdat-${{ github.ref_name }}.zip
      - run: python scripts/validate_codex_plugin.py --zip codex-plugin-sdat-${{ github.ref_name }}.zip  # 12 checks
      - upload-artifact: codex-plugin-zip
  create-release:
    needs: build-package
    runs-on: ubuntu-latest
    if: github.event.repository.default_branch == github.event.ref  # human-gated: only on default-branch tag
    steps:
      - download-artifact: codex-plugin-zip
      - run: echo "Release package ready for manual review — NOT published"  # no tag, no release, no publish
```

**Key constraint:** The `create-release` step emits a readiness report only. It does not create a Git tag (the tag is the trigger), does not create a GitHub Release, does not upload to PyPI, and does not submit to the OpenAI plugin directory.

---

## 4. Gate Criteria (before `create-release` runs)

| Gate | Requirement |
|---|---|
| G1 | `validate_codex_plugin.py` → 11/11 PASS |
| G2 | `build_codex_plugin.py` → ZIP builds successfully |
| G3 | `validate_codex_plugin.py --zip` → 12/12 PASS |
| G4 | Trigger is a `v*.*` tag push (human-initiated) |
| G5 | Tag is on the default branch (main) |

All gates must pass before `create-release` runs; `create-release` itself performs no release action.

---

## 5. What Is NOT Done by This Workflow

- [ ] No `git tag` creation
- [ ] No GitHub Release creation
- [ ] No PyPI upload
- [ ] No OpenAI plugin directory submission
- [ ] No branch merge
- [ ] No PR creation
- [ ] No modification to existing SDAT workflows

---

## 6. Relationship to Existing CI

This workflow is additive to any existing SDAT CI (lint, test, etc.). It does not replace, modify, or disable any existing workflow.

---

## 7. Release Decision Authority

The release decision (whether to proceed from "package ready" to actual tag/release/publish) rests entirely with the user. This workflow only reports readiness; it never acts unilaterally.

---

## 8. Files Touched / Created

| File | Action | Reason |
|---|---|---|
| `.github/workflows/codex-plugin-release.yml` | NOT created (Phase 1 prohibits) | Design only |

No existing file is modified.
