# ARCHITECTURE_DECISION.md — Skills-First vs MCP-Based vs Desktop-Only

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/ARCHITECTURE_DECISION.md`

---

## 1. Decision to Make

How should SDAT be packaged as an OpenAI Codex plugin? Three candidate architectures were evaluated:

| Option | Description |
|---|---|
| **A. Skills-first** | SDAT audit capability exposed primarily through `SKILL.md` workflows, backed by a lightweight MCP server for tool execution. |
| **B. MCP-based** | SDAT audit capability exposed primarily through an MCP server (stdio transport), with thin `SKILL.md` wrappers for discoverability. |
| **C. Desktop-only** | SDAT runs as a local desktop plugin, submitted for local execution only (no public directory listing). |

---

## 2. Evaluation Criteria

| Criterion | Weight | Rationale |
|---|---|---|
| Alignment with OpenAI plugin model | High | OpenAI docs position skills + MCP as the canonical combination. |
| Preservation of SDAT security invariants | Critical | Zero target mutation, drive-root rejection, secret exclusion, fail-open AI. |
| Offline determinism | High | SDAT's core must work without network or AI. |
| Ease of implementation in Phase 2 | Medium | Documentation must lead to an implementable plan. |
| Discoverability in ChatGPT/Codex | Medium | Skills improve activation clarity; MCP improves tool richness. |
| Distribution flexibility | Medium | Public directory vs desktop-only trade-offs. |

---

## 3. Option Analysis

### Option A: Skills-First (Recommended)

**Design:** A `SKILL.md` per major user goal (e.g., "audit a project for missing circuit breakers", "generate architecture gap report"), each backed by MCP tools that invoke SDAT's scanner/renderer pipeline. The plugin manifest declares skills + one MCP server.

**Pros:**
- Matches OpenAI's recommended pattern: "skills add repeatable workflows around MCP tools."
- Clear activation triggers via `SKILL.md` descriptions ("when to consider the skill").
- Workflow layer handles incomplete results, tool call ordering, output structuring.
- MCP server can be stdio-based (local) — no network required, preserving offline determinism.

**Cons:**
- More `SKILL.md` authoring effort than a thin MCP-only wrapper.
- Requires careful skill-to-MCP-tool mapping.

**Security alignment:** Strong. Skills can enforce read-only targets, drive-root rejection, and secret exclusion before invoking MCP tools.

---

### Option B: MCP-Based

**Design:** One MCP server exposing SDAT's full audit surface as tools (`sdat_audit`, `sdat_list_scanners`, `sdat_render_report`, etc.), with minimal `SKILL.md` wrappers for discoverability.

**Pros:**
- Simplest skill authoring (thin wrappers).
- Rich tool surface for the model to call directly.
- stdio transport keeps everything local and offline.

**Cons:**
- Weaker activation clarity — the model must discover tools rather than skills declaring "when to consider" them.
- Less guidance on tool call order and incomplete-result handling (the skill layer is what provides this).
- Risk of the model invoking audit tools in unsafe sequences without skill-level guardrails.

**Security alignment:** Moderate. Guardrails must live in the MCP server itself rather than in skill workflows.

---

### Option C: Desktop-Only

**Design:** SDAT plugin submitted for local execution only, not listed in the public plugin directory.

**Pros:**
- Simplest distribution — no public submission review.
- Full control over local installation (pip install, clone, `claude --plugin-dir`).

**Cons:**
- No discoverability in the public plugin directory.
- Users must manually install and configure.
- Does not leverage OpenAI's public plugin distribution model.

**Security alignment:** Strong (same as A/B), but distribution is limited.

---

## 4. Decision

**Selected: Option A — Skills-first, backed by a local stdio MCP server.**

### Rationale

1. **OpenAI alignment:** OpenAI's documentation explicitly positions skills as the workflow layer around MCP tools. Skills-first is the canonical pattern.
2. **Activation clarity:** `SKILL.md` descriptions tell the model when to consider each audit workflow, which is essential for a tool whose correct use depends on target selection and safety preconditions.
3. **Incomplete-result handling:** Skills define how to handle partial scan results, missing evidence, and fallback to deterministic reports — critical for an audit tool.
4. **Security guardrails:** Skills can enforce preconditions (reject drive roots, exclude secret files, confirm read-only intent) before delegating to MCP tools.
5. **Distribution flexibility:** The same plugin can be submitted to the public directory or run desktop-only; the architecture doesn't force either choice.

### What Phase 2 must build

| Artifact | Purpose | Document |
|---|---|---|
| `plugin.json` | Plugin manifest declaring name, version, skills, MCP server | [MANIFEST_SPECIFICATION.md](MANIFEST_SPECIFICATION.md) |
| `SKILL.md` files | Per-workflow activation + instructions | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| MCP server (stdio) | Exposes SDAT audit as callable tools | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| Skill-to-agent mapping | Which SDAT agent/scanner backs each skill | [PLUGIN_FEATURE_MAPPING.md](PLUGIN_FEATURE_MAPPING.md) |
| Directory layout | Where all plugin files live | [PLUGIN_STRUCTURE.md](PLUGIN_STRUCTURE.md) |

---

## 5. Non-Goals for Phase 1

- No production `plugin.json`, `SKILL.md`, or MCP server code is created.
- No existing SDAT source under `sdat/` is modified.
- No `pyproject.toml` or packaging changes are made.
- No PyPI release automation is changed.

All design decisions in this document are **proposals for Phase 2 implementation**, documented here for review and approval before any code is written.
