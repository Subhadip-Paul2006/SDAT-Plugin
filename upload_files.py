#!/usr/bin/env python3
"""Upload all SDAT source files to GitHub branch via Contents API."""
import os
import base64
import subprocess
import json
import sys

REPO = "Subhadip-Paul2006/SDAT-Plugin"
BRANCH = "claude/add-ruby-swift-dart-scanners"
ROOT = "D:\\sdat-clean"

# Directories and extensions to skip
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache",
             ".sdat-cache", ".sdat_cache", "egg-info", "dist", "build",
             "graphify-out", ".archify", ".agents", ".codex", ".venv", "venv", "env"}
SKIP_EXTENSIONS = {".pyc", ".pyd", ".so", ".dll", ".exe", ".bin", ".o", ".obj",
                   ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg",
                   ".pdf", ".zip", ".tar", ".gz", ".whl", ".egg", ".dll",
                   ".pdb", ".lib", ".a", ".class", ".jar", ".war", ".msi",
                   ".deb", ".rpm", ".dmg", ".iso", ".img", ".bin", ".dat",
                   ".log", ".swp", ".swo", ".DS_Store", ".thumbs.db"}

SKIP_FILES = {"pytest_run.log", "pytest-basetemp", "pytest-temp"}

def should_skip(path, relpath):
    """Check if a file should be skipped."""
    parts = relpath.replace("\\", "/").split("/")
    for part in parts:
        if part in SKIP_DIRS:
            return True
    _, ext = os.path.splitext(path)
    if ext.lower() in SKIP_EXTENSIONS:
        return True
    fname = os.path.basename(path)
    if fname in SKIP_FILES:
        return True
    # Skip hidden files/dirs (except .gitignore)
    for part in parts:
        if part.startswith(".") and part not in (".gitignore",):
            return True
    return False

def add_file(filepath, relpath):
    """Add a single file to the GitHub branch via Contents API."""
    try:
        with open(filepath, "rb") as f:
            content = base64.b64encode(f.read()).decode("ascii")
    except Exception as e:
        print(f"  SKIP (read error): {relpath} - {e}")
        return False

    payload = {
        "message": f"Add {relpath}",
        "content": content,
        "branch": BRANCH,
    }
    json_payload = json.dumps(payload)

    try:
        result = subprocess.run(
            ["gh", "api", "-X", "PUT",
             f"repos/{REPO}/contents/{relpath}",
             "--input", "-"],
            input=json_payload,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            print(f"  OK: {relpath}")
            return True
        else:
            # Check if it's a "already exists" error (422)
            if "already exists" in result.stderr or "422" in result.stderr:
                print(f"  EXISTS: {relpath}")
                return True
            print(f"  FAIL: {relpath} - {result.stderr[:200]}")
            return False
    except Exception as e:
        print(f"  ERROR: {relpath} - {e}")
        return False

def main():
    added = 0
    failed = 0
    skipped = 0

    for dirpath, dirnames, filenames in os.walk(ROOT):
        # Skip directories
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]

        for fname in sorted(filenames):
            full_path = os.path.join(dirpath, fname)
            relpath = os.path.relpath(full_path, ROOT).replace("\\", "/")

            if should_skip(full_path, relpath):
                skipped += 1
                continue

            # Skip README.md (already on main branch from initial commit)
            if relpath == "README.md":
                skipped += 1
                continue

            if add_file(full_path, relpath):
                added += 1
            else:
                failed += 1

    print(f"\n=== Summary ===")
    print(f"Added: {added}")
    print(f"Failed: {failed}")
    print(f"Skipped: {skipped}")
    print(f"\nBranch: {BRANCH}")
    print(f"Repo: https://github.com/{REPO}")

if __name__ == "__main__":
    main()
