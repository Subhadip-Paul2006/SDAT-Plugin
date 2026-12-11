# DISTRIBUTION_AND_PUBLISHING_GUIDE.md — Distribution & Publishing Guide for the SDAT Codex Plugin

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 1 — Documentation & Architecture Preparation (documentation only)
**Location:** `docs/codex-plugin/DISTRIBUTION_AND_PUBLISHING_GUIDE.md`

---

## 1. Purpose

This document describes how the SDAT Codex plugin can be distributed and published. It is a **specification for Phase 2** — no publishing, releases, tags, or PyPI changes are made in Phase 1.

No existing SDAT packaging (`pyproject.toml`) or release automation is modified.

---

## 2. Distribution Channels

Two channels are proposed (not mutually exclusive):

| Channel | Description | Phase 1 status |
|---|---|---|
| **OpenAI plugin directory (public)** | Upload and submit to OpenAI's public plugin directory for discovery in ChatGPT and Codex. | Proposed only |
| **Desktop-only / local** | Distributed for local execution: clone the repo, `pip install sdat-niriksha`, load via `claude --plugin-dir ./sdat-plugin`. No public listing. | Proposed only |

No channel is selected in Phase 1.

---

## 3. Publishing to the OpenAI Plugin Directory

Per OpenAI's published documentation, publishing involves:

1. Package the plugin (manifest `plugin.json`, skills, MCP server declaration `agents/openai.yaml`).
2. Upload and submit to OpenAI's public plugin directory.
3. Undergo review (if required by OpenAI).
4. Once approved, the plugin becomes discoverable in ChatGPT and Codex.

### Prerequisites (not yet created)

| Artifact | Status | Specification |
|---|---|---|
| `plugin.json` | Not created (Phase 1 prohibits) | [MANIFEST_SPECIFICATION.md](MANIFEST_SPECIFICATION.md) |
| `agents/openai.yaml` | Not created (Phase 1 prohibits) | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |
| `skills/*/SKILL.md` | Not created (Phase 1 prohibits) | [SKILLS_SPECIFICATION.md](SKILLS_SPECIFICATION.md) |
| MCP server code | Not created (Phase 1 prohibits) | [MCP_INTEGRATION_SPECIFICATION.md](MCP_INTEGRATION_SPECIFICATION.md) |

### Security review for publishing

Before any public submission, the following must be verified:

- [ ] `plugin.json` declares no API keys or tokens.
- [ ] `network.hosts: []` (no network access claimed by the plugin itself).
- [ ] AI enrichment is optional and fail-open.
- [ ] Drive-root rejection and secret file exclusion are enforced.
- [ ] Zero target code mutation is guaranteed.

---

## 4. Desktop-Only / Local Distribution

For local use without public listing:

1. User clones the SDAT repository.
2. User installs `sdat-niriksha` from `pyproject.toml` (v1.2).
3. User loads the plugin via `claude --plugin-dir ./sdat-plugin` (development load, hot-reload via `/reload-plugins`).
4. Skills and MCP server are resolved locally; no network required.

This matches SDAT's existing plugin install guidance:

```powershell
# Development load (hot-reload via /reload-plugins)
claude --plugin-dir ./sdat-plugin
```

---

## 5. PyPI & Package Considerations

| Item | Phase 1 status |
|---|---|
| `pyproject.toml` changes | None — not modified |
| New PyPI package for plugin | None — not created |
| Release tags | None — not created |
| Release automation | None — not modified |

If a separate PyPI package for the plugin is desired in Phase 2, it would declare `sdat-niriksha >=1.2` as a dependency and follow SDAT's semantic versioning alignment ([VERSIONING_AND_RELEASE_STRATEGY.md](VERSIONING_AND_RELEASE_STRATEGY.md)).

---

## 6. Release Gates (Before Any Publishing)

| Gate | Description |
|---|---|
| Manifest validation | `plugin.json` conforms to [MANIFEST_SPECIFICATION.md](MANIFEST_SPECIFICATION.md). |
| Skill validation | Every `SKILL.md` has required `name` and `description` frontmatter. |
| MCP tool tests | All MCP tools invoke correctly against `sdat-niriksha` v1.2. |
| Safety guard tests | Drive-root rejection, secret exclusion, read-only enforcement verified. |
| Fail-open tests | Audit completes without AI provider. |
| Version alignment | Plugin version matches SDAT `sdat-niriksha` minor version. |
| Documentation review | All `docs/codex-plugin/` documents reviewed and approved. |

No release is cut in Phase 1.

---

## 7. Version Alignment for Publishing

| Component | Version | Relationship |
|---|---|---|
| `sdat-niriksha` (library) | `1.2` | Dependency (minimum) |
| SDAT Codex plugin | `1.2.0` | Tracks SDAT major.minor; patch for plugin-only changes |

See [VERSIONING_AND_RELEASE_STRATEGY.md](VERSIONING_AND_RELEASE_STRATEGY.md) for full details.

---

## 8. What Phase 1 Does NOT Do

- [ ] No `plugin.json` is created.
- [ ] No `agents/openai.yaml` is created.
- [ ] No skills are published.
- [ ] No release or tag is created.
- [ ] No PyPI package is uploaded.
- [ ] No public plugin directory submission is made.
- [ ] No existing SDAT `pyproject.toml` or release workflow is modified.
