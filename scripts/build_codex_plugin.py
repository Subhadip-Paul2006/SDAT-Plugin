"""Build the SDAT Codex plugin distributable package.

Assembles the Codex plugin package from repo-root artifacts into a staging
directory, excluding secret files, and optionally produces a ZIP archive.
The package follows the canonical Codex plugin layout:

    <out>/.codex-plugin/
        plugin.json
        mcp.json
        agents/openai.yaml   (supplementary, copied if present)
        skills/*/SKILL.md
        mcp_server/...       (10 MCP tools + safety + stdio transport)
        README.md
        CHANGELOG.md
        .build_manifest.json (file inventory + SHA-256)

Usage:
    python scripts/build_codex_plugin.py [--out <dir>] [--zip] [--version <ver>]

Exit codes:
    0  package built successfully
    1  build failure (missing required file, secret detected, etc.)

This script only reads repo-root plugin artifacts and writes to the output
directory. It does not modify sdat/, tests/, pyproject.toml, or any GitHub
Actions workflow.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PLUGIN_JSON = REPO_ROOT / "plugin.json"
MCP_JSON = REPO_ROOT / "mcp.json"
AGENTS_YAML = REPO_ROOT / "agents" / "openai.yaml"
SKILLS_DIR = REPO_ROOT / "skills"
MCP_SERVER_DIR = REPO_ROOT / "mcp_server"
README = REPO_ROOT / "README.md"
CHANGELOG = REPO_ROOT / "CHANGELOG.md"

# Patterns whose presence anywhere in a file name marks it as a secret that
# must never be bundled into a distributable plugin package.
SECRET_PATTERNS = (".env", ".pem", ".key", "id_rsa", ".crt", ".cer", ".p12", ".jks", ".keystore")

REQUIRED_TOP_FILES = [PLUGIN_JSON, MCP_JSON, AGENTS_YAML]
REQUIRED_DIRS = [SKILLS_DIR, MCP_SERVER_DIR]


def _is_secret(path: Path) -> bool:
    name = path.name.lower()
    return any(pat in name for pat in SECRET_PATTERNS)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    digest.update(path.read_bytes())
    return digest.hexdigest()


def _copy_tree_excluding_secrets(src: Path, dst: Path) -> int:
    """Copy src (file or dir) into dst, skipping secret files. Returns 1 on
    secret-file detection (fatal) or 0 on success."""
    if src.is_file():
        if _is_secret(src):
            print(f"ERROR: secret file excluded from package: {src}")
            return 1
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return 0
    for f in sorted(src.rglob("*")):
        if f.is_file():
            if _is_secret(f):
                print(f"ERROR: secret file excluded from package: {f}")
                return 1
            rel = f.relative_to(src)
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)
    return 0


def build(out_dir: Path, version: str, make_zip: bool) -> int:
    out_dir.mkdir(parents=True, exist_ok=True)
    package_dir = out_dir / ".codex-plugin"
    if package_dir.exists():
        shutil.rmtree(package_dir)
    package_dir.mkdir(parents=True)

    # Required top-level manifest files.
    for src in REQUIRED_TOP_FILES:
        if not src.exists():
            print(f"ERROR: required file missing: {src}")
            return 1
        shutil.copy2(src, package_dir / src.name)

    # Supplementary OpenAI tool declaration (non-canonical but shipped).
    if AGENTS_YAML.exists():
        (package_dir / "agents").mkdir(parents=True, exist_ok=True)
        shutil.copy2(AGENTS_YAML, package_dir / "agents" / "openai.yaml")

    # Skills (each with SKILL.md).
    if _copy_tree_excluding_secrets(SKILLS_DIR, package_dir / "skills") != 0:
        return 1

    # MCP server implementation (10 tools + safety + stdio transport).
    if _copy_tree_excluding_secrets(MCP_SERVER_DIR, package_dir / "mcp_server") != 0:
        return 1

    # Optional repo-root README / CHANGELOG if present.
    for optional in (README, CHANGELOG):
        if optional.exists():
            shutil.copy2(optional, package_dir / optional.name)

    # Emit build manifest inventory (path + SHA-256) for integrity validation.
    inventory = []
    for f in sorted(package_dir.rglob("*")):
        if f.is_file():
            rel = f.relative_to(package_dir)
            inventory.append({"path": str(rel), "sha256": _sha256(f)})
    manifest_path = package_dir / ".build_manifest.json"
    manifest_path.write_text(
        json.dumps(inventory, indent=2), encoding="utf-8"
    )
    # Include the manifest itself in the inventory so the distributable
    # ZIP ships .build_manifest.json alongside the files it describes.
    inventory.append(
        {"path": ".build_manifest.json", "sha256": _sha256(manifest_path)}
    )

    print(f"Built plugin package at {package_dir} ({len(inventory)} files)")

    if make_zip:
        zip_path = out_dir / f"sdat-codex-plugin-{version}.zip"
        if zip_path.exists():
            zip_path.unlink()
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for entry in inventory:
                zf.write(package_dir / entry["path"], entry["path"])
        print(f"Wrote ZIP archive: {zip_path}")

    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the SDAT Codex plugin package.")
    parser.add_argument("--out", default="dist/sdat-codex-plugin", help="Output directory.")
    parser.add_argument(
        "--zip", action="store_true", help="Also produce a ZIP archive."
    )
    parser.add_argument(
        "--version", default="1.2.0", help="Plugin version (used for ZIP name)."
    )
    args = parser.parse_args(argv)

    return build(Path(args.out), args.version, args.zip)


if __name__ == "__main__":
    sys.exit(main())