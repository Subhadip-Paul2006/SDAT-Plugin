# SKILLS_SPECIFICATION.md — Skill Definitions for the SDAT Codex Plugin

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/SKILLS_SPECIFICATION.md`

---

## 1. Purpose

This document specifies the `SKILL.md` skill definitions for the SDAT Codex plugin. Each skill declares a `name` and `description` (frontmatter) plus body instructions for the model. It is a **specification for Phase 2** — no `SKILL.md` files are created in Phase 1.

No existing SDAT source is modified.

---

## 2. Skill Format

Each `SKILL.md` follows this structure:

```markdown
---
name: <skill-id>
description: <activation trigger / "when to consider this skill">
---

<skill body instructions>
```

Required frontmatter:
- `name` — skill identifier (e.g. `"audit"`)
- `description` — human-readable activation trigger

---

## 3. The 7 Skills

| # | Skill ID | Name | Description (activation trigger) | MCP Tools | SDAT Features |
|---|----------|------|-----------------------------------|-----------|---------------|
| 1 | `audit` | Architecture Audit | "Audit a codebase against canonical system-design rules" | `sdat_audit`, `sdat_run_swarm`, `sdat_render_report` | Orchestrator, swarm, CEM, rules, renderers |
| 2 | `gaps` | Gap Analysis | "Generate an architecture gap report" | `sdat_audit`, `sdat_render_report` | Orchestrator, renderers, gap analysis |
| 3 | `classify` | Codebase Classification | "Classify a codebase's primary type and frameworks" | `sdat_classify` | Classifier |
| 4 | `config` | Config Inspection | "Inspect SDAT configuration" | `sdat_config_show` | Config (three-tier resolution) |
| 5 | `misconfig` | Misconfiguration Detection | "Detect misconfigurations in a codebase" | `sdat_audit`, `sdat_evaluate_concepts` | Rules engine, 109 concepts |
| 6 | `scan` | Targeted Scan | "Run a targeted scan of a codebase" | `sdat_scan`, `sdat_extract_evidence` | Scanners (7 languages), CEM |
| 7 | `version` | Version | "Show SDAT and plugin versions" | `sdat_version` | CLI version |

---

## 4. Skill → MCP Tool Mapping

Each skill delegates to one or more MCP tools:

| Skill | Primary MCP Tool | Supporting MCP Tools |
|---|---|---|
| `audit` | `sdat_audit` | `sdat_run_swarm`, `sdat_render_report` |
| `gaps` | `sdat_audit` | `sdat_render_report` |
| `classify` | `sdat_classify` | — |
| `config` | `sdat_config_show` | — |
| `misconfig` | `sdat_evaluate_concepts` | `sdat_audit` |
| `scan` | `sdat_scan` | `sdat_extract_evidence` |
| `version` | `sdat_version` | — |

---

## 5. What Phase 1 Does NOT Do

- [ ] No `SKILL.md` files created.
- [ ] No skill-to-MCP-tool mapping implemented.
- [ ] No existing SDAT source modified.
