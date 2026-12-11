# INSTALLATION_AND_UPDATES.md — End-User Install, Usage, Updates & Uninstall

**Repository:** SDAT / NIRĪKṢĀ (`sdat-niriksha`, v1.2)
**Phase:** Phase 4 — Release Engineering & Automated Distribution
**Location:** `docs/codex-plugin/INSTALLATION_AND_UPDATES.md`

---

## 1. Purpose

This document describes how an end-user installs, uses, updates, and uninstalls the SDAT Codex plugin in desktop-only / local mode. It is a **user-facing guide** written in Phase 1 for use once the plugin artifacts exist (Phase 2+). **No installation is performed in this session.**

---

## 2. Prerequisites

| Prerequisite | Version | Notes |
|---|---|---|
| `sdat-niriksha` (SDAT library) | `>=1.2` | Installed from PyPI or source |
| Python | `>=3.10` | Tested on 3.10–3.13 |
| Claude Code / Codex | Latest | Loads the plugin via `--plugin-dir` |
| Network | Optional | Not required; SDAT core is 100% offline |

---

## 3. Installation (Desktop-Only / Local)

### Option A: Development load (recommended for testing)

Clone the SDAT repository, then load the plugin directory:

```powershell
# Clone the repo
git clone https://github.com/Subhadip-Paul2006/sdat-niriksha.git
cd sdat-niriksha

# Install SDAT library
pip install sdat-niriksha>=1.2

# Load the Codex plugin (hot-reload via /reload-plugins)
claude --plugin-dir ./sdat-plugin
```

### Option B: Installed package (once a packaged release exists)

If a packaged plugin distribution is available (Phase 2+), point Claude Code at the package directory:

```powershell
claude --plugin-dir ./path/to/codex-plugin-sdat-v1.2.0
```

---

## 4. Usage

Once loaded, the plugin's skills are available in Codex. Example invocations:

| Goal | Skill / Command |
|---|---|
| Audit a project for missing circuit breakers | `skills/audit/SKILL.md` workflow |
| Generate an architecture gap report | `skills/gaps/SKILL.md` workflow |
| Classify a codebase's primary type | `skills/classify/SKILL.md` workflow |
| Inspect SDAT configuration | `skills/config/SKILL.md` workflow |
| Detect misconfigurations | `skills/misconfig/SKILL.md` workflow |
| Run a targeted scan | `skills/scan/SKILL.md` workflow |
| Show plugin/SDAT version | `skills/version/SKILL.md` workflow |

Each skill declares its activation trigger ("when to consider this skill") in its `SKILL.md`.

### Example: run an audit

```powershell
# Via the native SDAT CLI (unchanged)
python -m sdat audit <target> --config config/sdat.config.yaml --output-dir docs/audit

# Via the plugin skill (once implemented)
/sdat-audit:run <target>
```

Audit artifacts (`01-inventory.md`…`04-remediation.md`, `index.html`, `telemetry.json`) are written to `docs/audit/` (or your configured output dir).

---

## 5. Updates

### From source (development)

```powershell
cd sdat-niriksha
git pull
pip install -e .  # or pip install sdat-niriksha>=1.2
claude --plugin-dir ./sdat-plugin  # reload
```

### From a packaged release

Point `--plugin-dir` at the new version directory:

```powershell
claude --plugin-dir ./path/to/codex-plugin-sdat-v1.2.1
```

Use `/reload-plugins` to hot-reload without restarting Claude Code.

---

## 6. Uninstall

Simply stop loading the plugin directory:

```powershell
# Remove the --plugin-dir flag, or point it elsewhere
claude  # without --plugin-dir
```

No files are written to the target repository; no uninstall cleanup is needed beyond removing the plugin directory reference.

---

## 7. Security Boundaries

| Boundary | Enforcement |
|---|---|
| Zero target code mutation | Plugin never edits target repository code |
| Secret file exclusion | `.env*`, `*.pem`, `*.key`, `id_rsa*`, certificate stores never read |
| Drive-root rejection | `C:\`, `/` rejected as scan targets |
| AI optional / fail-open | Audit completes without AI provider |
| No network by plugin | `network.hosts: []` |

---

## 8. What This Guide Does NOT Cover

- [ ] Public OpenAI plugin directory installation (not performed in Phase 1)
- [ ] PyPI package installation for the plugin (no separate PyPI package in Phase 1)
- [ ] Git ref install (designed but not activated)
- [ ] GitHub Release installation (no release created)

---

## 9. Support

For issues with the SDAT core (`sdat/`), see the SDAT repository. For issues with the Codex plugin (`sdat-plugin/`), see the plugin's `CHANGELOG.md` and `MAINTENANCE_AND_SUPPORT.md`.
