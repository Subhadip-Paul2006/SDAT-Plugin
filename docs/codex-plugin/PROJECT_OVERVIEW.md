# PROJECT_OVERVIEW.md — SDAT & Codex Plugin Context

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/PROJECT_OVERVIEW.md`

---

## 1. What Is SDAT?

SDAT (System Design Audit Tool, internal codename **NIRĪKṢĀ** / तन्त्रविन्यास-निरीक्षा) is an open-source, provider-agnostic, portable architecture auditor. It bridges the gap between high-level architectural theory and actual source-code implementation truth by extracting concrete AST evidence across multi-language codebases and auditing them against canonical distributed systems rules.

### Core philosophy

- **"Names are clues; behavior is evidence."** SDAT never issues a false `IMPLEMENTED` decision based solely on a class name or import — it requires verifiable behavioral execution from AST facts.
- **AI is optional.** The deterministic core (AST scanners, Common Evidence Model, two-tier swarm, Jinja2 report renderers) operates 100% offline with zero external network calls. AI enrichment via `sdat.ai.gateway` is strictly additive and fails open.
- **Zero target code mutation.** SDAT never edits, patches, refactors, or deletes code in the target repository.

---

## 2. Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ (tested on 3.10, 3.11, 3.12, 3.13) |
| CLI | `sdat` and `niriksha` entry points → `sdat.cli:main` |
| Subcommands | `audit`, `setup`, `config`, `providers`, `version` |
| Scanners (7 languages) | Python `ast`, TypeScript/JS (Babel/token regex), Go AST, Rust, C/C++, PHP, Java/Kotlin |
| Core modules | `sdat.cli`, `sdat.orchestrator`, `sdat.discovery`, `sdat.scanners`, `sdat.evidence`, `sdat.knowledge`, `sdat.rules`, `sdat.swarm`, `sdat.ai`, `sdat.renderer`, `sdat.classifier` |
| Config | `config/sdat.config.yaml` (three-tier resolution: CLI flag → repo checkout → bundled package default) |
| Linter/Formatter | `ruff` |
| Tests | `pytest` (837-test regression suite under `tests/`) |
| Packaging | `pyproject.toml`, PyPI distribution `sdat-niriksha` |

---

## 3. Key Architectural Facts

- **Two-tier swarm:** Foundation agents F-01…F-20 (caching, retries, circuit breakers, rate limiting, auth, DB, observability, etc.) run first; domain agents D-01…D-24 (API design, DevOps, frontend, Web3, ML) run in parallel. Fallback agent F-99 runs last.
- **109 canonical system-design concepts** across categories (caching, resilience, observability, concurrency, connection management, data/storage, security, rate limiting, idempotency, scalability, messaging, API/web, DevOps, frontend, ML/NLP).
- **Report outputs:** `01-inventory.md`, `02-gaps.md`, `03-misconfigurations.md`, `04-remediation.md`, `index.html`, `telemetry.json`.
- **Secret hygiene:** `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores are permanently excluded from scanning. Drive roots (`C:\`, `/`) are rejected.
- **Agent contract:** `SwarmAgent` protocol with `agent_id`, `agent_name`, and `run(project_context) -> dict`. Agents emit structured decisions (status: implemented/missing/misconfigured/unknown; priority: critical/high/medium/low/info).

---

## 4. The Codex Plugin

The SDAT Codex plugin wraps SDAT as an OpenAI Codex-compatible plugin:

- **Architecture:** Skills-first + local stdio MCP server (see `ARCHITECTURE_DECISION.md`)
- **7 skills:** `audit`, `gaps`, `classify`, `config`, `misconfig`, `scan`, `version`
- **10 MCP tools:** `sdat_audit`, `sdat_scan`, `sdat_extract_evidence`, `sdat_evaluate_concepts`, `sdat_render_report`, `sdat_run_swarm`, `sdat_ai_enrich`, `sdat_classify`, `sdat_config_show`, `sdat_version`
- **Version:** 1.2.0 (tracks SDAT `sdat-niriksha` v1.2)
- **Security:** Read-only target, drive-root rejection, secret file exclusion, AI optional/fail-open, no network (`network.hosts: []`)
- **Distribution:** Desktop-only / local (Phase 1); public directory TBD

---

## 5. Plugin Security Invariants

| Invariant | Enforcement |
|---|---|
| Zero target code mutation | Plugin never edits target repository code |
| Secret file exclusion | `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores never read |
| Drive-root rejection | `C:\`, `/` rejected as scan targets |
| AI optional / fail-open | Audit completes without AI provider |
| No network by plugin | `network.hosts: []` |
| No credentials | No API keys/tokens in `plugin.json`, `register.ts`, or `hooks.json` |
| Error sanitization | No tracebacks leaked to client |

---

## 6. What Phase 1 Does NOT Do

- [ ] No `plugin.json` created.
- [ ] No `SKILL.md` files created.
- [ ] No MCP server created.
- [ ] No existing SDAT source modified.
- [ ] No publishing, release, tag, push, or PR.
