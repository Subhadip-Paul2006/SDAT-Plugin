"""Pytest configuration and fixtures for the SDAT Codex Plugin test suite."""

from __future__ import annotations

import json
import os
import site
import sys
import tempfile
from pathlib import Path

import pytest

# Ensure `import sdat` resolves to sdat-niriksha (installed via PyPI at
# site-packages) rather than an incomplete local `sdat/` directory that may
# shadow it on sys.path (e.g. when running from the SDAT clone checkout).
_repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (_repo_root, ""):
    if _p in sys.path:
        sys.path.remove(_p)
for _sp in reversed(site.getsitepackages()):
    if _sp in sys.path:
        sys.path.remove(_sp)
    sys.path.insert(0, _sp)


@pytest.fixture
def tmp_target_dir():
    """Create a temporary directory with a small Python project for testing."""
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp)
        (target / "main.py").write_text("import os\nimport sys\nprint('hello')\n")
        (target / "utils.py").write_text("def helper():\n    return 42\n")
        (target / "requirements.txt").write_text("requests>=2.0\n")
        yield target


@pytest.fixture
def tmp_output_dir():
    """Create a temporary output directory for report tests."""
    with tempfile.TemporaryDirectory() as tmp:
        yield Path(tmp)


@pytest.fixture
def sample_decisions():
    """Return a list of sample decision dicts for render tests."""
    return [
        {
            "concept_id": "foundation.caching",
            "concept_name": "Caching",
            "status": "implemented",
            "priority": "high",
            "confidence": 0.9,
            "evidence": [
                {"file": "main.py", "line": 1, "snippet": "import redis", "note": ""}
            ],
            "misconfiguration": None,
            "gaps": [],
            "recommendation": "Consider adding TTL to cache writes.",
        },
        {
            "concept_id": "resilience.circuit-breaker",
            "concept_name": "Circuit Breaker",
            "status": "missing",
            "priority": "critical",
            "confidence": 0.85,
            "evidence": [],
            "misconfiguration": None,
            "gaps": ["No circuit breaker library observed"],
            "recommendation": "Add pybreaker or opossum.",
        },
    ]


@pytest.fixture
def sample_decisions_json(sample_decisions):
    """Return sample decisions as a JSON string."""
    return json.dumps(sample_decisions)