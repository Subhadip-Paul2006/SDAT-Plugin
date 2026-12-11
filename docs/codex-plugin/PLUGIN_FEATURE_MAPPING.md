# PLUGIN_FEATURE_MAPPING.md — SDAT Features → Codex Plugin Capabilities

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/PLUGIN_FEATURE_MAPPING.md`

---

## 1. Purpose

This document maps SDAT's core features (scanners, swarm, Common Evidence Model, report renderers, classifier) to Codex plugin capabilities (skills, MCP tools). It is a **specification for Phase 2** — no mapping is implemented in Phase 1.

No existing SDAT source is modified.

---

## 2. SDAT Feature Inventory

| Feature | Description | Location |
|---|---|---|
| Python AST scanner | Python `ast`-based scanning | `sdat.scanners` |
| TypeScript/JS scanner | Babel/token regex scanning | `sdat.scanners` |
| Go AST scanner | Go AST scanning | `sdat.scanners` |
| Rust scanner | Rust scanning | `sdat.scanners` |
| C/C++ scanner | C/C++ scanning | `sdat.scanners` |
| PHP scanner | PHP scanning | `sdat.scanners` |
| Java/Kotlin scanner | Java/Kotlin scanning | `sdat.scanners` |
| Common Evidence Model (CEM) | Normalized evidence representation | `sdat.evidence` |
| Two-tier swarm | F-01…F-20 foundation + D-01…D-24 domain + F-99 fallback | `sdat.swarm` |
| Rules engine | 109 canonical system-design concepts | `sdat.rules` / knowledge base |
| Report renderers | Jinja2 report renderers (5 outputs) | `sdat.renderer` |
| Classifier | Codebase type/framework classification | `sdat.classifier` |
| AI gateway | Optional AI enrichment (fail-open) | `sdat.ai.gateway` |
| CLI | `sdat` and `niriksha` entry points | `sdat.cli` |
| Orchestrator | Audit orchestration | `sdat.orchestrator` |
| Discovery | Target discovery | `sdat.discovery` |
| Config | Three-tier config resolution | `config/sdat.config.yaml` |

---

## 3. Skill → MCP Tool → SDAT Feature Mapping

| Skill | MCP Tool(s) | SDAT Features | Activation Trigger |
|---|---|---|---|
| `audit` | `sdat_audit`, `sdat_run_swarm`, `sdat_render_report` | Orchestrator, swarm, CEM, renderers, 109 concepts | "Audit a codebase against canonical system-design rules" |
| `gaps` | `sdat_audit`, `sdat_render_report` | Orchestrator, renderers, gap analysis | "Generate an architecture gap report" |
| `classify` | `sdat_classify` | Classifier | "Classify a codebase's primary type and frameworks" |
| `config` | `sdat_config_show` | Config (three-tier resolution) | "Inspect SDAT configuration" |
| `misconfig` | `sdat_audit`, `sdat_evaluate_concepts` | Rules engine, 109 concepts, misconfiguration detection | "Detect misconfigurations in a codebase" |
| `scan` | `sdat_scan`, `sdat_extract_evidence` | Scanners (7 languages), CEM, evidence extraction | "Run a targeted scan of a codebase" |
| `version` | `sdat_version` | CLI version | "Show SDAT and plugin versions" |

---

## 4. MCP Tool → SDAT Feature Mapping

| MCP Tool | SDAT Features | Safety Guards Applied |
|---|---|---|
| `sdat_audit` | Orchestrator, swarm, CEM, rules, renderers | Drive-root, secret exclude, read-only |
| `sdat_scan` | Scanners (7 languages), CEM | Drive-root, secret exclude, read-only |
| `sdat_extract_evidence` | CEM, evidence extraction | Drive-root, secret exclude, read-only |
| `sdat_evaluate_concepts` | Rules engine, 109 concepts, knowledge base | Drive-root, secret exclude, read-only |
| `sdat_render_report` | Renderers (Jinja2, 5 outputs) | Drive-root, secret exclude, read-only |
| `sdat_run_swarm` | Swarm (F-01…F-20, D-01…D-24, F-99) | Drive-root, secret exclude, read-only |
| `sdat_ai_enrich` | AI gateway (fail-open, optional) | Fail-open; audit completes without AI |
| `sdat_classify` | Classifier | Drive-root, secret exclude, read-only |
| `sdat_config_show` | Config (three-tier resolution) | Read-only (config inspection only) |
| `sdat_version` | CLI version | None (no target) |

---

## 5. What Phase 1 Does NOT Do

- [ ] No skill-to-MCP-tool mapping is implemented.
- [ ] No MCP server is created.
- [ ] No existing SDAT source is modified.
