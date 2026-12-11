# SDAT Codex Plugin — Documentation Index

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4E.1 — Release Preparation Complete (all preflight issues resolved; release NOT cut — awaiting user authorization)
**Target location:** `docs/codex-plugin/` (documentation); implementation artifacts at repo root: `plugin.json`, `mcp.json`, `agents/openai.yaml`, `skills/`, `mcp_server/`, `scripts/validate_codex_plugin.py`, `.github/workflows/codex-plugin-validation.yml`
**Phase 3 report:** `PHASE_3_IMPLEMENTATION_REPORT.md` (repo root)
**No existing SDAT source, tests, packaging, or workflows were modified.**

---

## Purpose

This directory contains complete, implementation-ready documentation explaining how SDAT (NIRĪKṢĀ) becomes an OpenAI Codex-compatible plugin. The documents are organized to support two consumption modes:

1. **Sequential reading** — read top-to-bottom for a full architectural understanding.
2. **Direct lookup** — each document is self-contained and references related documents via markdown links.

These documents describe *what to build* and *why*, not *how to write code*. No SKILL.md files, plugin manifests, MCP servers, PyPI changes, commits, tags, PRs, or releases are produced in Phase 1.

---

## Document Map

| # | Document | Purpose | Status |
|---|----------|---------|--------|
| 1 | [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | SDAT and Codex plugin context, scope, security invariants | complete |
| 2 | [OFFICIAL_REQUIREMENTS.md](OFFICIAL_REQUIREMENTS.md) | Official OpenAI Codex plugin requirements, SKILL.md, manifest, MCP, publishing | complete |
| 3 | [ARCHITECTURE_DECISION.md](ARCHITECTURE_DECISION.md) | Skills-first vs MCP-based vs desktop-only architecture decision | complete |
| 4 | [PLUGIN_FEATURE_MAPPING.md](PLUGIN_FEATURE_MAPPING.md) | Mapping SDAT features (scanners, swarm, CEM, reports) to Codex plugin capabilities | complete |
| 5 | [PLUGIN_STRUCTURE.md](PLUGIN_STRUCTURE.md) | Proposed directory layout, file inventory, ownership within `docs/codex-plugin/` | complete |
| 6 | [MANIFEST_SPECIFICATION.md](MANIFEST_SPECIFICATION.md) | Plugin manifest (`plugin.json`) schema, required/optional fields, examples | complete |
| 7 | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) | Skill definitions (SKILL.md format), activation triggers, skill-to-agent mapping | complete |
| 8 | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) | MCP server design, tool inventory, transport, auth, fail-open behavior | complete |
| 9 | [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) | Security invariants, secret hygiene, drive-root rejection, zero target mutation | complete |
| 10 | [VERSIONING_AND_RELEASE_STRATEGY.md](VERSIONING_AND_RELEASE_STRATEGY.md) | Version alignment with SDAT v1.2, semver strategy, release gates | complete |
| 11 | [GITHUB_ACTIONS_CICD_DESIGN.md](GITHUB_ACTIONS_CICD_DESIGN.md) | CI pipeline design for plugin validation, testing, and publishing | complete |
| 12 | [TESTING_AND_VALIDATION_PLAN.md](TESTING_AND_VALIDATION_PLAN.md) | Skill activation tests, MCP integration tests, end-to-end audit flow tests | complete |
| 13 | [DISTRIBUTION_AND_PUBLISHING_GUIDE.md](DISTRIBUTION_AND_PUBLISHING_GUIDE.md) | Publishing to OpenAI plugin directory, desktop-only distribution, PyPI relationship | complete |
| 14 | [MAINTENANCE_AND_SUPPORT.md](MAINTENANCE_AND_SUPPORT.md) | Ongoing maintenance, support channels, deprecation policy | complete |
| 15 | [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md) | Phased implementation plan, dependencies, milestones, success criteria | complete |
| 16 | [IMPLEMENTATION_HANDOFF.md](IMPLEMENTATION_HANDOFF.md) | What Phase 2 implementers need: file inventory, interfaces, decisions, open questions | complete |
| 17 | [PHASE_2_IMPLEMENTATION_REPORT.md](../../PHASE_2_IMPLEMENTATION_REPORT.md) | Phase 2 implementation report: artifacts created, test results, security compliance | complete |
| 18 | [PHASE_3_COMPATIBILITY_AUDIT.md](PHASE_3_COMPATIBILITY_AUDIT.md) | Codex runtime compatibility audit: manifest vs official schema, mismatches, corrections | complete |
| 19 | [PLUGIN_PACKAGE_VALIDATION.md](PLUGIN_PACKAGE_VALIDATION.md) | Manifest + ZIP package validation spec; validation script | complete |
| 20 | [SKILL_ACTIVATION_EVALUATION.md](SKILL_ACTIVATION_EVALUATION.md) | 35-case skill activation evaluation across 7 skills | complete |
| 21 | [MCP_PROTOCOL_VALIDATION.md](MCP_PROTOCOL_VALIDATION.md) | Stdio JSON-RPC protocol + 10-tool contract validation | complete |
| 22 | [SECURITY_REGRESSION_REPORT.md](SECURITY_REGRESSION_REPORT.md) | Security invariant regression tests (existing + proposed) | complete |
| 23 | [PHASE_3_IMPLEMENTATION_REPORT.md](../../PHASE_3_IMPLEMENTATION_REPORT.md) | Phase 3 implementation report: deliverables, verification, CI gate | complete |
| 24 | [PHASE_4_RELEASE_READINESS_AUDIT.md](PHASE_4_RELEASE_READINESS_AUDIT.md) | Release-readiness baseline, open blockers (B1–B4), gate criteria, official-docs research, verdict | complete |
| 25 | [GITHUB_MARKETPLACE_DESIGN.md](GITHUB_MARKETPLACE_DESIGN.md) | GitHub-hosted Codex marketplace design: canonical package dir, marketplace.json, validation, package integrity, install | complete |
| 26 | [RELEASE_VERSIONING_POLICY.md](RELEASE_VERSIONING_POLICY.md) | Plugin version alignment with sdat-niriksha, declared versions, bump procedure, pre-release gates | complete |
| 27 | [GITHUB_ACTIONS_RELEASE_DESIGN.md](GITHUB_ACTIONS_RELEASE_DESIGN.md) | Additive codex-plugin-release.yml workflow design (validate + build-package, human-gated, no publish) | complete |
| 28 | [INSTALLATION_AND_UPDATES.md](INSTALLATION_AND_UPDATES.md) | End-user desktop-only/local install, usage, updates, uninstall, security boundaries | complete |
| 29 | [DISTRIBUTION_READINESS.md](DISTRIBUTION_READINESS.md) | Distribution readiness criteria (R1–R12), blockers B1–B4, verdict | complete |
| 30 | [RELEASE_RUNBOOK.md](RELEASE_RUNBOOK.md) | Step-by-step release procedure, pre-flight authorization checklist, rollback/abort | complete |
| 31 | [OPENAI_DIRECTORY_SUBMISSION_READINESS.md](OPENAI_DIRECTORY_SUBMISSION_READINESS.md) | OpenAI plugin directory submission prerequisites + security review (S1–S10), not submitted | complete |
| 32 | [PHASE_4_IMPLEMENTATION_REPORT.md](PHASE_4_IMPLEMENTATION_REPORT.md) | Phase 4 implementation report: deliverables, verification status | complete |
| 33 | [PHASE_4C_FINAL_VALIDATION_REPORT.md](PHASE_4C_FINAL_VALIDATION_REPORT.md) | Phase 4C final blocker closure + release candidate validation: B1–B4 status, test counts, ZIP checksum, MCP runtime results | complete |
| 34 | [PHASE_4D_FINAL_RELEASE_QUALIFICATION.md](PHASE_4D_FINAL_RELEASE_QUALIFICATION.md) | Phase 4D final release qualification: all gates pass (PASS WITH CONDITIONS), E2E results, release decision pending user authorization | complete |
| 35 | [PHASE_4E_PREFLIGHT_REPORT.md](PHASE_4E_PREFLIGHT_REPORT.md) | Phase 4E preflight report: critical gaps identified (working tree not clean, not on main, workflow lacks tag/release steps); resolved in Phase 4E.1 | complete |
| 36 | [PHASE_4E1_RELEASE_PREPARATION_REPORT.md](PHASE_4E1_RELEASE_PREPARATION_REPORT.md) | Phase 4E.1 release preparation: repository identity resolved, scope isolated on worktree from main, workflow completed, marketplace path aligned, ZIP rebuilt+validated+extract-tested, integration tests run | complete |

---

## How to Use This Documentation

- **Implementers** should start with [ARCHITECTURE_DECISION.md](ARCHITECTURE_DECISION.md), then [PLUGIN_STRUCTURE.md](PLUGIN_STRUCTURE.md), followed by [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md).
- **Reviewers** should verify [SECURITY_AND_PRIVACY.md](SECURITY_AND_PRIVACY.md) against SDAT's existing safety invariants in `sdat/discovery.py` and `sdat/orchestrator.py`.
- **CI engineers** should use [GITHUB_ACTIONS_CICD_DESIGN.md](GITHUB_ACTIONS_CICD_DESIGN.md) and [TESTING_AND_VALIDATION_PLAN.md](TESTING_AND_VALIDATION_PLAN.md).
- **Release managers** should use [VERSIONING_AND_RELEASE_STRATEGY.md](VERSIONING_AND_RELEASE_STRATEGY.md) and [DISTRIBUTION_AND_PUBLISHING_GUIDE.md](DISTRIBUTION_AND_PUBLISHING_GUIDE.md).

---

## Source of Truth References

- SDAT package: `sdat-niriksha` v1.2 on PyPI — https://pypi.org/project/sdat-niriksha/
- SDAT repository: https://github.com/Subhadip-Paul2006/sdat-niriksha
- OpenAI Codex plugin concepts: https://developers.openai.com/plugins/concepts/skills
- OpenAI Codex build skills: https://developers.openai.com/plugins/build/skills
- SDAT docs hub: `docs/index.md` (within this repository)
- SDAT architecture: `docs/architecture.md` (within this repository)

---

## Phase 1 Restrictions (Verbatim)

- Do not modify existing source files during this inspection.
- All newly created or modified files must remain inside `docs/codex-plugin/`.
- Do not modify existing documentation outside this directory.
- MUST NOT: implement the Codex plugin; create production plugin manifests; create production skills; implement MCP servers; modify Python source code; modify existing SDAT architecture; modify `pyproject.toml`; change package dependencies; modify existing GitHub Actions workflows; change PyPI release automation; modify existing tests; change existing security controls; publish anything; create releases or tags; push commits; open pull requests; merge branches.
