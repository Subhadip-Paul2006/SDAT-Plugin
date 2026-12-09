# CLAUDE.md — SDAT (System Design Audit Tool / NIRĪKṢĀ)

Project-specific instructions for Claude Code when working on the SDAT repository. Loaded at session start; defines project overview, tech stack, and coding conventions.

## Project Overview

SDAT (System Design Audit Tool, internal codename **NIRĪKṢĀ** / तन्त्रविन्यास-निरीक्षा) is an open-source, provider-agnostic, portable architecture auditor. It bridges the gap between high-level architectural theory and actual source-code implementation truth by extracting concrete AST evidence across multi-language codebases and auditing them against canonical distributed systems rules.

Core philosophy (from `README.md` and `docs/architecture.md`):
- **"Names are clues; behavior is evidence."** SDAT never issues a false `IMPLEMENTED` decision based solely on a class name or import — it requires verifiable behavioral execution from AST facts.
- **AI is optional.** The deterministic core (AST scanners, Common Evidence Model, two-tier swarm, Jinja2 report renderers) operates 100% offline with zero external network calls. AI enrichment via `sdat.ai.gateway` is strictly additive and fails open.
- **Zero target code mutation.** SDAT never edits, patches, refactors, or deletes code in the target repository.

## Tech Stack

- **Language:** Python 3.10+ (tested on 3.10, 3.11, 3.12, 3.13)
- **CLI:** `sdat` and `niriksha` entry points → `sdat.cli:main`
- **Subcommands:** `audit`, `setup`, `config`, `providers`, `version`
- **Scanners (7 languages):** Python `ast`, TypeScript/JS (Babel/token regex), Go AST, Rust, C/C++, PHP, Java/Kotlin
- **Core modules:** `sdat.cli`, `sdat.orchestrator`, `sdat.discovery`, `sdat.scanners`, `sdat.evidence`, `sdat.knowledge`, `sdat.rules`, `sdat.swarm`, `sdat.ai`, `sdat.renderer`, `sdat.classifier`
- **Config:** `config/sdat.config.yaml` (three-tier resolution: CLI flag → repo checkout → bundled package default)
- **Linter/Formatter:** `ruff`
- **Tests:** `pytest` (837-test regression suite under `tests/`)
- **Packaging:** `pyproject.toml`, PyPI distribution `sdat-niriksha`

## Key Architectural Facts (grounded in docs/)

- **Two-tier swarm:** Foundation agents F-01…F-20 (caching, retries, circuit breakers, rate limiting, auth, DB, observability, etc.) run first; domain agents D-01…D-24 (API design, DevOps, frontend, Web3, ML) run in parallel. Fallback agent F-99 runs last.
- **109 canonical system-design concepts** across categories (caching, resilience, observability, concurrency, connection management, data/storage, security, rate limiting, idempotency, scalability, messaging, API/web, DevOps, frontend, ML/NLP).
- **Report outputs:** `01-inventory.md`, `02-gaps.md`, `03-misconfigurations.md`, `04-remediation.md`, `index.html`, `telemetry.json`.
- **Secret hygiene:** `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores are permanently excluded from scanning. Drive roots (`C:\`, `/`) are rejected.
- **Agent contract:** `SwarmAgent` protocol with `agent_id`, `agent_name`, and `run(project_context) -> dict`. Agents emit structured decisions (status: implemented/missing/misconfigured/unknown; priority: critical/high/medium/low/info).

## Coding Conventions

- Python 3.10+ syntax; use `from __future__ import annotations` where needed.
- Lint and format with `ruff` (`make lint` / `make format`).
- All new scanner/agent code must respect `is_secret_file()` — never read secret files.
- Agent decisions must cite concrete `file + line + snippet` evidence (per AGENTS.md §5 rule 2).
- Never introduce a mandatory runtime AI dependency into the core audit path (AGENTS.md §11 invariant 1).
- AI interactions must pass through `sdat/ai/gateway.py` only (invariant 2).

## Common Commands

```powershell
# Run a full audit
python -m sdat audit <target> --config config/sdat.config.yaml --output-dir docs/audit

# Run tests
python -m pytest tests/ -v

# Lint
python -m ruff check sdat/ tests/

# Format
python -m ruff format sdat/ tests/

# Rebuild KB index
python -c "from sdat.kb import rebuild_index; rebuild_index()"

# Or via the wrapper
./run.sh audit [TARGET]
```

## SDAT Claude Code Plugin (mod)

SDAT ships a Claude Code **mod** (plugin) at `sdat-plugin/` that enhances (never replaces) the native `/sdat-audit` slash command with in-session UI:

- **Results pane** — audit summary + report-file links beside the transcript
- **Band above the prompt** — live implemented/missing/misconfigured counts
- **Mod commands** — `/sdat-audit:run`, `/sdat-status`, `/sdat-audit:open`
- **Tool-call guards** — blocks secret-file writes (`.env`, `*.pem`, `*.key`, `id_rsa*`) and drive-root traversal (`C:\`, `/`)

### Install & load

```powershell
# Development load (hot-reload via /reload-plugins)
claude --plugin-dir ./sdat-plugin
```

### Mod commands

| Command | What it does |
|---|---|
| `/sdat-audit:run <target>` | Runs `sdat audit <target>`; surfaces results in the SDAT pane |
| `/sdat-status` | Plugin load state, audit count, tool-call count |
| `/sdat-audit:open` | Opens the latest `index.html` report beside the chat |

The native `/sdat-audit <target>` continues to work unchanged. Audit artifacts (`01-inventory.md`…`04-remediation.md`, `index.html`, `telemetry.json`) are written to `docs/audit/` (or your configured output dir).

### Validate & test

```powershell
claude plugin validate --strict ./sdat-plugin
claude plugin test
```

### Security

- No API keys/tokens embedded in `plugin.json`, `register.ts`, or `hooks.json`
- `plugin.json` declares `network.hosts: []` (no network access)
- AI enrichment is optional; the core audit is 100% deterministic offline
- Mods run unsandboxed — install only from trusted sources

No SDAT source code under `sdat/` is modified by the plugin. Full architecture: `.claude/PLUGIN_ARCHITECTURE_ADR.md`. Plugin roadmap: `.claude/PLUGIN_BUILD_PLAN.md`.
