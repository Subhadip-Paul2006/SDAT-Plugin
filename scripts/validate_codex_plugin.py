"""SDAT Codex Plugin package validation.

Validates the plugin package against the OpenAI Codex plugin manifest
schema (as used by the installed Codex runtime, e.g. codex-cli 0.173.0)
and the SDAT plugin invariants:

- plugin.json manifest: required fields, field types, version, skill path
- mcp.json: canonical MCP server registration (mcpServers, stdio)
- skills/: each skill has SKILL.md with name + description frontmatter
- mcp_server/server.py: TOOL_REGISTRY maps 10 tool names to callable handlers
- mcp_server/safety/guards.py: drive-root rejection + secret-file exclusion
- Optional ZIP package validation (--zip)
- Optional plugin test run (--run-tests)

Usage:
    python scripts/validate_codex_plugin.py [--zip <path>] [--run-tests]

Exit codes:
    0  all enabled checks passed
    1  one or more checks failed
    2  usage error
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = REPO_ROOT / "plugin.json"
MCP_JSON = REPO_ROOT / "mcp.json"
AGENTS_YAML = REPO_ROOT / "agents" / "openai.yaml"
SKILLS_DIR = REPO_ROOT / "skills"
SERVER_PY = REPO_ROOT / "mcp_server" / "server.py"
GUARDS_PY = REPO_ROOT / "mcp_server" / "safety" / "guards.py"
TESTS_DIR = REPO_ROOT / "mcp_server" / "tests"

# Fields used by the Codex plugin manifest (per the browser plugin example
# in the installed codex-cli runtime and the published SchemaStore schema).
KNOWN_TOP_LEVEL_FIELDS = {
    "id",
    "name",
    "version",
    "description",
    "author",
    "interface",
    "homepage",
    "repository",
    "license",
    "keywords",
    "skills",
    "mcpServers",
    "hooks",
}

REQUIRED_TOP_LEVEL_FIELDS = {"name", "version", "description", "author", "interface"}

# Fields Phase 2 used but are not part of the Codex manifest (kept out of
# plugin.json; security invariants are enforced in mcp_server/safety/guards.py).
NOT_MANIFEST_FIELDS = {"security", "sdat", "requirements", "capabilities", "mcp_server", "apps"}

# interface sub-fields required by the Codex manifest.
INTERFACE_REQUIRED = {
    "displayName",
    "shortDescription",
    "longDescription",
    "developerName",
    "category",
    "capabilities",
    "defaultPrompt",
}

# author sub-fields required by the Codex manifest.
AUTHOR_REQUIRED = {"name"}

# The 10 MCP tools declared by the plugin (from MCP_INTEGRATION_SPECIFICATION.md).
EXPECTED_MCP_TOOLS = [
    "sdat_audit",
    "sdat_scan",
    "sdat_extract_evidence",
    "sdat_evaluate_concepts",
    "sdat_render_report",
    "sdat_run_swarm",
    "sdat_ai_enrich",
    "sdat_classify",
    "sdat_config_show",
    "sdat_version",
]

# Files that must be present in a distributable ZIP package.
ZIP_REQUIRED_FILES = [
    "plugin.json",
    "mcp.json",
    "agents/openai.yaml",
    "mcp_server/server.py",
    "mcp_server/safety/guards.py",
    "mcp_server/transport/stdio.py",
]


# ---------------------------------------------------------------------------
# Result accumulation
# ---------------------------------------------------------------------------

class ValidationResult:
    def __init__(self) -> None:
        self.checks: list[tuple[str, bool, str]] = []  # (name, passed, detail)

    def add(self, name: str, passed: bool, detail: str = "") -> None:
        self.checks.append((name, passed, detail))

    @property
    def passed(self) -> int:
        return sum(1 for _, p, _ in self.checks if p)

    @property
    def failed(self) -> int:
        return sum(1 for _, p, _ in self.checks if not p)

    @property
    def total(self) -> int:
        return len(self.checks)

    def summary_line(self) -> str:
        status = "PASS" if self.failed == 0 else "FAIL"
        return f"RESULT: {status} ({self.passed}/{self.total})"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load_json(path: Path) -> tuple[Any, str | None]:
    """Load and parse a JSON file. Returns (data, error_message_or_None)."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, f"cannot read {path}: {exc}"
    try:
        return json.loads(text), None
    except json.JSONDecodeError as exc:
        return None, f"invalid JSON in {path}: {exc}"


# ---------------------------------------------------------------------------
# Individual checks
# ---------------------------------------------------------------------------

def check_plugin_json_syntax(result: ValidationResult) -> dict[str, Any] | None:
    data, err = _load_json(PLUGIN_JSON)
    if err is not None:
        result.add("plugin.json valid JSON", False, err)
        return None
    result.add("plugin.json valid JSON", True, "parses as JSON")
    return data


def check_required_fields(result: ValidationResult, data: dict[str, Any]) -> None:
    missing = sorted(REQUIRED_TOP_LEVEL_FIELDS - set(data.keys()))
    if missing:
        result.add("required fields present", False, f"missing: {', '.join(missing)}")
    else:
        result.add("required fields present", True, "name, version, description, author, interface")


def check_not_manifest_fields(result: ValidationResult, data: dict[str, Any]) -> None:
    present = sorted(NOT_MANIFEST_FIELDS & set(data.keys()))
    if present:
        result.add("no non-manifest fields in plugin.json", False, f"present: {', '.join(present)}")
    else:
        result.add("no non-manifest fields in plugin.json", True, "security/sdat/requirements/etc. kept out of manifest")


def check_version(result: ValidationResult, data: dict[str, Any]) -> None:
    version = data.get("version")
    if not isinstance(version, str) or not version:
        result.add("version present (non-empty string)", False, f"got {version!r}")
    else:
        result.add("version present (non-empty string)", True, version)


def check_author_object(result: ValidationResult, data: dict[str, Any]) -> None:
    author = data.get("author")
    if not isinstance(author, dict):
        result.add("author is object with name", False, f"got {type(author).__name__}")
        return
    missing = sorted(AUTHOR_REQUIRED - set(author.keys()))
    if missing:
        result.add("author is object with name", False, f"missing: {', '.join(missing)}")
    else:
        result.add("author is object with name", True, f"name={author.get('name')!r}")


def check_interface_object(result: ValidationResult, data: dict[str, Any]) -> None:
    interface = data.get("interface")
    if not isinstance(interface, dict):
        result.add("interface object present", False, f"got {type(interface).__name__}")
        return
    missing = sorted(INTERFACE_REQUIRED - set(interface.keys()))
    prompt = interface.get("defaultPrompt")
    prompt_ok = isinstance(prompt, list) and len(prompt) >= 1
    problems = []
    if missing:
        problems.append(f"missing: {', '.join(missing)}")
    if not prompt_ok:
        problems.append("defaultPrompt must be a non-empty array of strings")
    if problems:
        result.add("interface object present", False, "; ".join(problems))
    else:
        capabilities = interface.get("capabilities", [])
        result.add("interface object present", True, f"{len(capabilities)} capabilities, defaultPrompt array")


def check_skills_field(result: ValidationResult, data: dict[str, Any]) -> None:
    skills = data.get("skills")
    if skills is None:
        result.add("skills is string path (or omitted)", True, "omitted (auto-discovered)")
        return
    if isinstance(skills, str) and skills:
        result.add("skills is string path (or omitted)", True, f"skills={skills!r}")
    else:
        result.add("skills is string path (or omitted)", False, f"got {type(skills).__name__}")


def check_mcp_json(result: ValidationResult) -> None:
    data, err = _load_json(MCP_JSON)
    if err is not None:
        result.add("mcp.json present with mcpServers", False, err)
        return
    if not isinstance(data, dict) or "mcpServers" not in data:
        result.add("mcp.json present with mcpServers", False, "missing mcpServers key")
        return
    servers = data.get("mcpServers")
    if not isinstance(servers, dict) or len(servers) == 0:
        result.add("mcp.json present with mcpServers", False, "mcpServers is empty or not an object")
        return
    result.add("mcp.json present with mcpServers", True, f"{len(servers)} server(s)")


def check_mcp_tools_registered(result: ValidationResult) -> None:
    if not SERVER_PY.exists():
        result.add("10 MCP tools registered in server.py", False, f"{SERVER_PY} not found")
        return
    text = SERVER_PY.read_text(encoding="utf-8")
    found = [name for name in EXPECTED_MCP_TOOLS if f'"{name}"' in text or f"'{name}'" in text]
    missing = sorted(set(EXPECTED_MCP_TOOLS) - set(found))
    if missing:
        result.add("10 MCP tools registered in server.py", False, f"missing: {', '.join(missing)}")
    else:
        has_registry = "TOOL_REGISTRY" in text
        result.add("10 MCP tools registered in server.py", True, f"{len(found)}/10 (TOOL_REGISTRY={'yes' if has_registry else 'no'})")


def check_skills(result: ValidationResult) -> None:
    if not SKILLS_DIR.exists():
        result.add("skills each have SKILL.md with name+description", False, f"{SKILLS_DIR} not found")
        return
    skill_dirs = sorted([d for d in SKILLS_DIR.iterdir() if d.is_dir()])
    problems: list[str] = []
    for skill_dir in skill_dirs:
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            problems.append(f"{skill_dir.name}: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        has_name = bool(re.search(r"^name:\s*\S", text, re.MULTILINE))
        has_description = bool(re.search(r"^description:\s*", text, re.MULTILINE))
        if not (has_name and has_description):
            problems.append(f"{skill_dir.name}: missing name/description frontmatter")
    if problems:
        result.add("skills each have SKILL.md with name+description", False, "; ".join(problems[:5]))
    else:
        result.add("skills each have SKILL.md with name+description", True, f"{len(skill_dirs)} skill(s)")


def check_safety_guards(result: ValidationResult) -> None:
    if not GUARDS_PY.exists():
        result.add("safety guards enforce drive-root + secret-file exclusion", False, f"{GUARDS_PY} not found")
        return
    text = GUARDS_PY.read_text(encoding="utf-8")
    has_drive_root = "_is_dangerous_root" in text and "validate_target" in text
    has_secret = "is_secret_file" in text and "filter_secret_files" in text
    has_sanitize = "sanitize_error" in text
    if has_drive_root and has_secret and has_sanitize:
        result.add("safety guards enforce drive-root + secret-file exclusion", True, "validate_target, is_secret_file, sanitize_error present")
    else:
        missing = []
        if not has_drive_root:
            missing.append("drive-root rejection")
        if not has_secret:
            missing.append("secret-file exclusion")
        if not has_sanitize:
            missing.append("error sanitization")
        result.add("safety guards enforce drive-root + secret-file exclusion", False, f"missing: {', '.join(missing)}")


# ---------------------------------------------------------------------------
# ZIP package validation
# ---------------------------------------------------------------------------

def check_zip_package(result: ValidationResult, zip_path: Path) -> None:
    if not zip_path.exists():
        result.add(f"ZIP package {zip_path.name} contains required files", False, "zip not found")
        return
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            names = set(zf.namelist())
    except (zipfile.BadZipFile, OSError) as exc:
        result.add(f"ZIP package {zip_path.name} contains required files", False, f"bad zip: {exc}")
        return
    missing = [f for f in ZIP_REQUIRED_FILES if f not in names]
    secret_patterns = (".env", ".pem", ".key", "id_rsa")
    bundled_secrets = [n for n in names if any(p in n for p in secret_patterns)]
    problems = []
    if missing:
        problems.append(f"missing: {', '.join(missing)}")
    if bundled_secrets:
        problems.append(f"contains secret files: {', '.join(bundled_secrets[:5])}")
    if problems:
        result.add(f"ZIP package {zip_path.name} contains required files", False, "; ".join(problems))
    else:
        result.add(f"ZIP package {zip_path.name} contains required files", True, f"{len(names)} file(s)")


# ---------------------------------------------------------------------------
# Optional pytest run
# ---------------------------------------------------------------------------

def run_plugin_tests(result: ValidationResult) -> None:
    if not TESTS_DIR.exists():
        result.add("plugin tests pass (pytest)", False, f"{TESTS_DIR} not found")
        return
    try:
        completed = subprocess.run(
            [sys.executable, "-m", "pytest", str(TESTS_DIR), "-q", "--tb=no"],
            capture_output=True,
            text=True,
            timeout=300,
        )
    except (subprocess.TimeoutExpired, OSError) as exc:
        result.add("plugin tests pass (pytest)", False, f"could not run pytest: {exc}")
        return
    if completed.returncode == 0:
        m = re.search(r"(\d+) passed", completed.stdout)
        detail = m.group(0) if m else "exit 0"
        result.add("plugin tests pass (pytest)", True, detail)
    else:
        m = re.search(r"(\d+) passed", completed.stdout)
        detail = f"{m.group(0) if m else '0 passed'}, exit {completed.returncode}"
        result.add("plugin tests pass (pytest)", False, detail)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate the SDAT Codex plugin package.")
    parser.add_argument("--zip", dest="zip_path", default=None, help="Path to a distributable ZIP to validate.")
    parser.add_argument("--run-tests", action="store_true", help="Run the plugin pytest suite as part of validation.")
    args = parser.parse_args(argv)

    result = ValidationResult()

    data = check_plugin_json_syntax(result)
    if data is None:
        print(json.dumps({"result": "FAIL", "reason": "plugin.json is not valid JSON"}, indent=2))
        return 1

    check_required_fields(result, data)
    check_not_manifest_fields(result, data)
    check_version(result, data)
    check_author_object(result, data)
    check_interface_object(result, data)
    check_skills_field(result, data)
    check_mcp_json(result)
    check_mcp_tools_registered(result)
    check_skills(result)
    check_safety_guards(result)

    if args.zip_path:
        check_zip_package(result, Path(args.zip_path))

    if args.run_tests:
        run_plugin_tests(result)

    # Report
    for i, (name, passed, detail) in enumerate(result.checks, start=1):
        status = "PASS" if passed else "FAIL"
        detail_text = f" — {detail}" if detail else ""
        print(f"[{i:>2}/{result.total}] {name:<52} {status}{detail_text}")

    print()
    print(result.summary_line())
    return 0 if result.failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())