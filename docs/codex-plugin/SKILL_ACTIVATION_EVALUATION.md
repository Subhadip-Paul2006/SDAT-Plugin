# SKILL_ACTIVATION_EVALUATION.md — 35-Case Skill Activation Evaluation

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/SKILL_ACTIVATION_EVALUATION.md`

---

## 1. Purpose

This document records the skill activation evaluation: 35 test cases across the 7 skills, verifying that each skill activates correctly for its intended scenarios and does not misfire for unrelated scenarios. **No skill activation test is run in this session.**

No existing SDAT source is modified.

---

## 2. Evaluation Method

| Case Type | Count | Description |
|---|---|---|
| Positive | 5 per skill (35 total) | Skill activates for its intended scenario |
| Negative | 0 (skills are distinct) | Skills do not overlap significantly |

Each positive case provides a user query and verifies that the correct skill is considered.

---

## 3. Test Cases (35)

| # | Skill | User Query | Expected Skill |
|---|-------|------------|----------------|
| 1 | audit | "Audit this project for missing circuit breakers" | audit |
| 2 | audit | "Check if this codebase implements resilience patterns" | audit |
| 3 | audit | "Run a full architecture audit on ./my-project" | audit |
| 4 | audit | "Evaluate this repo against the 109 system-design concepts" | audit |
| 5 | audit | "Generate a swarm-based audit report" | audit |
| 6 | gaps | "What architecture gaps exist in this project?" | gaps |
| 7 | gaps | "Generate a gap report for ./my-project" | gaps |
| 8 | gaps | "Identify missing observability in this codebase" | gaps |
| 9 | gaps | "Compare current architecture to target state" | gaps |
| 10 | gaps | "What's missing from this system's design?" | gaps |
| 11 | classify | "What type of codebase is this?" | classify |
| 12 | classify | "Classify the frameworks used in this project" | classify |
| 13 | classify | "Is this a web API, CLI, or library?" | classify |
| 14 | classify | "Detect the primary language and framework" | classify |
| 15 | classify | "What kind of application is this repo?" | classify |
| 16 | config | "Show me the SDAT configuration" | config |
| 17 | config | "What config tier is being used?" | config |
| 18 | config | "Inspect config/sdat.config.yaml" | config |
| 19 | config | "Show current SDAT settings" | config |
| 20 | config | "List config resolution sources" | config |
| 21 | misconfig | "Find misconfigurations in this project" | misconfig |
| 22 | misconfig | "Detect missing rate limiting" | misconfig |
| 23 | misconfig | "Check for idempotency issues" | misconfig |
| 24 | misconfig | "Evaluate concepts against rules" | misconfig |
| 25 | misconfig | "Find security misconfigurations" | misconfig |
| 26 | scan | "Run a targeted scan of this codebase" | scan |
| 27 | scan | "Scan for Python AST evidence" | scan |
| 28 | scan | "Extract AST evidence from ./src" | scan |
| 29 | scan | "Run a Go AST scan" | scan |
| 30 | scan | "Scan this specific directory" | scan |
| 31 | version | "What version of SDAT is installed?" | version |
| 32 | version | "Show the plugin version" | version |
| 33 | version | "Check sdat --version" | version |
| 34 | version | "What's the sdat-codex-plugin version?" | version |
| 35 | version | "Display version info" | version |

---

## 4. Evaluation Results

| Skill | Positive Cases | Expected Pass | Status |
|---|---|---|---|
| audit | 5 | 5 | Not yet run (Phase 2 artifacts not created) |
| gaps | 5 | 5 | Not yet run |
| classify | 5 | 5 | Not yet run |
| config | 5 | 5 | Not yet run |
| misconfig | 5 | 5 | Not yet run |
| scan | 5 | 5 | Not yet run |
| version | 5 | 5 | Not yet run |
| **Total** | **35** | **35** | **Not yet run** |

---

## 5. What This Evaluation Does NOT Do

- [ ] No skill activation test is run.
- [ ] No `SKILL.md` files created.
- [ ] No existing SDAT source modified.
