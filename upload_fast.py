#!/usr/bin/env python3
"""Upload all SDAT source files to GitHub branch via Contents API (fast, direct HTTP)."""
import os
import base64
import json
import subprocess
import sys
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock

REPO = "Subhadip-Paul2006/SDAT-Plugin"
BRANCH = "claude/add-ruby-swift-dart-scanners"
ROOT = "D:\\sdat-clean"

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache",
             ".sdat-cache", ".sdat_cache", "egg-info", "dist", "build",
             "graphify-out", ".archify", ".agents", ".codex", ".venv", "venv", "env"}
SKIP_EXTENSIONS = {".pyc", ".pyd", ".so", ".dll", ".exe", ".bin", ".o", ".obj",
                   ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg",
                   ".pdf", ".zip", ".tar", ".gz", ".whl", ".egg", ".dll",
                   ".pdb", ".lib", ".a", ".class", ".jar", ".war", ".msi",
                   ".deb", ".rpm", ".dmg", ".iso", ".img", ".bin", ".dat",
                   ".log", ".swp", ".swo", ".DS_Store", ".thumbs.db"}
SKIP_FILES = {"pytest_run.log"}

# Get token from gh auth
token = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True).stdout.strip()
if not token:
    print("ERROR: no gh token found")
    sys.exit(1)

BASE = f"https://api.github.com/repos/{REPO}/contents/"

lock = Lock()
stats = {"added": 0, "failed": 0, "skipped": 0, "exists": 0}


def should_skip(relpath):
    parts = relpath.replace("\\", "/").split("/")
    for part in parts:
        if part in SKIP_DIRS:
            return True
    _, ext = os.path.splitext(relpath)
    if ext.lower() in SKIP_EXTENSIONS:
        return True
    fname = os.path.basename(relpath)
    if fname in SKIP_FILES:
        return True
    for part in parts:
        if part.startswith(".") and part not in (".gitignore",):
            return True
    return False


def add_file(args):
    filepath, relpath = args
    try:
        with open(filepath, "rb") as f:
            content = base64.b64encode(f.read()).decode("ascii")
    except Exception as e:
        with lock:
            stats["skipped"] += 1
            print(f"  SKIP (read): {relpath}")
        return False

    payload = {
        "message": f"Add {relpath}",
        "content": content,
        "branch": BRANCH,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + relpath, data=data, method="PUT")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            if resp.status in (200, 201):
                with lock:
                    stats["added"] += 1
                    print(f"  OK: {relpath}")
                return True
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        if e.code == 422 and ("already exists" in body or "sha" in body.lower()):
            with lock:
                stats["exists"] += 1
                stats["added"] += 1
                print(f"  EXISTS: {relpath}")
            return True
        with lock:
            stats["failed"] += 1
            print(f"  FAIL: {relpath} - HTTP {e.code} {body[:150]}")
        return False
    except Exception as e:
        with lock:
            stats["failed"] += 1
            print(f"  ERROR: {relpath} - {e}")
        return False


def main():
    files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS and not d.startswith(".")]
        for fname in sorted(filenames):
            full_path = os.path.join(dirpath, fname)
            relpath = os.path.relpath(full_path, ROOT).replace("\\", "/")
            if relpath == "README.md":
                continue
            if should_skip(relpath):
                with lock:
                    stats["skipped"] += 1
                continue
            files.append((full_path, relpath))

    print(f"Total files to upload: {len(files)}")
    print(f"Branch: {BRANCH}")
    print(f"Repo: https://github.com/{REPO}")

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(add_file, f) for f in files]
        for future in as_completed(futures):
            future.result()

    print(f"\n=== Summary ===")
    print(f"Added: {stats['added']} (incl {stats['exists']} already-existed)")
    print(f"Failed: {stats['failed']}")
    print(f"Skipped: {stats['skipped']}")
    print(f"\nBranch: {BRANCH}")
    print(f"Repo: https://github.com/{REPO}")
    print(f"PR URL: https://github.com/{REPO}/compare/main...{BRANCH}")


if __name__ == "__main__":
    main()
