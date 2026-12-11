"""Safety guards for SDAT Codex Plugin MCP tools.

Enforces SDAT's security invariants before every MCP tool execution:
- Drive-root rejection (C:\\, D:\\, /)
- Secret file exclusion (.env*, *.pem, *.key, id_rsa*, certs)
- Read-only target enforcement (no writes into target repo)
- AI fail-open (enriched by the AI gateway layer)

SDAT source references:
- sdat/orchestrator.py:_is_dangerous_root()
- sdat/orchestrator.py:is_secret_file(), FORBIDDEN_SECRET_NAMES/EXTENSIONS
"""

from __future__ import annotations

import ntpath
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any


class SafetyViolationError(PermissionError):
    """Raised when a safety guard blocks an operation."""


def _is_dangerous_root(target: str | Path) -> bool:
    """Return True if target represents a filesystem root on POSIX or Windows."""
    raw = str(target).strip()
    if not raw or raw in ("/", "\\", "//", r"\\"):
        return True

    # Check POSIX root representations
    if raw in ("/", "//") or PurePosixPath(raw).parts == ("/",):
        return True

    # Check Windows drive root or UNC share root (evaluated cross-platform)
    drive, rest = ntpath.splitdrive(raw)
    if drive and rest in ("", "\\", "/", "\\\\", "//"):
        return True
    wp = PureWindowsPath(raw)
    if wp.drive and (len(wp.parts) == 1 or wp.parts == (wp.drive,) or wp.parts == (f"{wp.drive}\\",)):
        return True

    # Check resolved native platform path
    try:
        p = Path(target).resolve()
        if p.parent == p or str(p) in (r"\\", "/"):
            return True
    except Exception:
        pass

    return False


def validate_target(target: str | Path) -> Path:
    """Validate a target path for scanning/auditing.

    Rejects drive roots and returns the resolved absolute path.
    Raises SafetyViolationError for unsafe targets.
    """
    if _is_dangerous_root(target):
        raise SafetyViolationError(
            f"Target '{target}' is a drive root or filesystem root and cannot be scanned."
        )
    resolved = Path(target).resolve()
    if not resolved.exists():
        raise SafetyViolationError(f"Target path does not exist: {target}")
    if not resolved.is_dir():
        raise SafetyViolationError(f"Target path is not a directory: {target}")
    return resolved


def is_secret_file(p: str | Path) -> bool:
    """Return True if path points to a secret or credential file per SECURITY.md."""
    path = Path(p)
    name_lower = path.name.lower()
    forbidden_names = {
        ".env", ".env.local", ".env.production", ".env.staging", ".env.test",
        "id_rsa", "id_ed25519", "id_ecdsa", "id_dsa",
    }
    forbidden_extensions = {
        "key", "pem", "p12", "pfx", "pkcs12", "keystore", "jks",
    }
    if name_lower in forbidden_names or name_lower.startswith(".env"):
        return True
    ext = path.suffix.lower().lstrip(".")
    if ext in forbidden_extensions:
        return True
    return False


def filter_secret_files(paths: list[Path]) -> list[Path]:
    """Return paths with secret files removed."""
    return [p for p in paths if not is_secret_file(p)]


def sanitize_error(error: Exception, sdat_invariant: str | None = None) -> dict[str, Any]:
    """Build a sanitized error dict for MCP error responses (no stack traces, no secrets)."""
    return {
        "error": {
            "code": type(error).__name__.lower().replace("error", ""),
            "message": str(error),
            "sdat_invariant": sdat_invariant,
        }
    }
