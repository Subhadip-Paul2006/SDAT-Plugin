"""MCP server package for the SDAT Codex Plugin (NIRĪKṢĀ / sdat-niriksha v1.2).

Exposes SDAT's public interfaces as 10 MCP tools over stdio transport.
All tools are read-only against the target repository; safety guards enforce
drive-root rejection, secret-file exclusion, and AI fail-open before any call.
"""

__version__ = "1.2.0"

# ┌──────────────────────────────────────────────────────────────────────┐
# │ sys.path guard: ensure `sdat` resolves to sdat-niriksha 1.2 at       │
# │ site-packages, never to the incomplete local sdat/ clone tree.       │
# │ Runs once when any mcp_server.* module is imported — before any      │
# │ tool module's sdat imports execute.                                  │
# │                                                                      │
# │ pytest inserts repo rootdir/cwd into sys.path, which shadows the     │
# │ installed package with the local clone's sdat/ (missing core         │
# │ modules: ai/config.py, classifier/classifier.py, scanners/base.py,   │
# │ renderer/renderer.py, swarm/orchestrator.py, swarm/registry.py).     │
# │                                                                      │
# │ # noqa: E402 — the site-packages path must be inserted before        │
# │ downstream sdat imports in this package's modules.                   │
# └──────────────────────────────────────────────────────────────────────┘
import os as _os  # noqa: E402
import site as _site  # noqa: E402
import sys as _sys  # noqa: E402

_site_packages = _site.getsitepackages()[0]
_repo_root = _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))

for _path in (_site_packages, _repo_root, ""):
    while _path in _sys.path:
        _sys.path.remove(_path)
_sys.path.insert(0, _site_packages)

# Pre-import sdat from site-packages so it is cached in sys.modules before
# any tool module's handle() runs. This guards against any code path that
# re-inserts the repo root into sys.path between __init__ and handle().
try:
    import sdat as _sdat_guard  # noqa: E402
except ModuleNotFoundError:
    raise RuntimeError(
        "sdat-niriksha is not installed in this Python environment. "
        "Install it with: pip install sdat-niriksha==1.2\n"
        "The SDAT Codex Plugin requires sdat-niriksha at runtime."
    ) from None

# Verify sdat resolves to site-packages (not an incomplete local clone tree)
# and that the installed version is compatible with this plugin.
try:
    import importlib.metadata as _meta  # noqa: E402
    _sdat_version = _meta.version("sdat-niriksha")
except Exception:  # pragma: no cover - metadata unavailable
    _sdat_version = "unknown"

def _version_tuple(v: str) -> tuple[int, ...]:
    try:
        return tuple(int(x) for x in v.split("."))
    except ValueError:  # pragma: no cover - non-numeric version
        return (0,)


if _sdat_version not in ("unknown",) and _version_tuple(_sdat_version) < (1, 2):
    raise RuntimeError(
        f"sdat-niriksha {_sdat_version} is installed, but the SDAT Codex Plugin "
        "requires sdat-niriksha >= 1.2. Upgrade with: pip install -U sdat-niriksha"
    )

del _site_packages, _repo_root, _sdat_guard
