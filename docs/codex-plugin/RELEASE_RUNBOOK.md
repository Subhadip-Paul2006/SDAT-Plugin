# RELEASE_RUNBOOK.md — Step-by-Step Release Procedure

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/RELEASE_RUNBOOK.md`

---

## 1. Purpose

This runbook defines the step-by-step release procedure for the SDAT Codex plugin v1.2.0. **No tag, release, push, or PR is created without explicit user authorization.**

---

## 2. Pre-Flight Authorization Checklist

All items must be confirmed by the user before any release step:

- [ ] User has reviewed all Phase 1–4 documentation
- [ ] User has approved the architecture decision (skills-first + local stdio MCP server)
- [ ] User has authorized Phase 4E.3C (branch + release commit, local only)
- [ ] User understands: no push, no tag, no release, no PR, no PyPI, no OpenAI directory submission without separate authorization
- [ ] User understands: original SHA-1 repo and commit `54592a6e66493928f8ed41cf1cd941e936658f48` preserved as archival source

---

## 3. Release Steps

| Step | Action | Authorization Required |
|---|---|---|
| 1 | Verify SHA-256 clone at `D:\sdatsha256-clone` | No |
| 2 | Write all `docs/codex-plugin/*.md` files to destination | No (documentation) |
| 3 | Verify no path conflicts with existing main files | No |
| 4 | Run validations: manifest 11/11, ZIP 12/12, 57 MCP tests, security, lint | No |
| 5 | Create branch `release/sdat-codex-plugin-v1.2.0` from SHA-256 main | **User authorization (Phase 4E.3C)** |
| 6 | Create release commit: `feat(codex): prepare SDAT plugin v1.2.0 release` | **User authorization (Phase 4E.3C)** |
| 7 | Write `docs/codex-plugin/PHASE_4E3C_SHA256_MIGRATION_REPORT.md` | No (documentation) |
| 8 | STOP — await renewed explicit authorization before push/PR | **User authorization** |

---

## 4. Stop Point

**Work stops at Step 8.** No push, no tag, no GitHub Release, no PR, no PyPI upload, no OpenAI plugin directory submission without separate explicit user authorization.

---

## 5. Rollback / Abort

| Scenario | Action |
|---|---|
| User does not authorize push/PR | Branch and commit remain local; nothing is pushed |
| User wants to abandon | Delete the local branch; commit is not pushed |
| User wants to revise | Amend or reset the local commit; nothing is pushed |

---

## 6. What This Runbook Does NOT Do

- [ ] No Git tag `v1.2.0` created.
- [ ] No GitHub Release created.
- [ ] No push to remote.
- [ ] No PR opened.
- [ ] No PyPI upload.
- [ ] No OpenAI plugin directory submission.
- [ ] No existing SDAT source modified.
