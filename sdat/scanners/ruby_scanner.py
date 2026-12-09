"""Ruby scanner for SDAT — conforms to LanguageScanner protocol.

This module exposes RubyScanner, which connects directly to the comprehensive
pattern-detection engine in sdat.scanners.ruby.
"""

from __future__ import annotations

from .ruby import (
    RubyScanner,
    _scan_ruby_evidence,
    _scan_ruby_file,
    discover_ruby_files,
    extract_ruby_evidence,
    extract_ruby_signals,
    scan_ruby_project,
    scan_ruby_project_evidence,
)

__all__ = [
    "RubyScanner",
    "_scan_ruby_evidence",
    "_scan_ruby_file",
    "discover_ruby_files",
    "extract_ruby_evidence",
    "extract_ruby_signals",
    "scan_ruby_project",
    "scan_ruby_project_evidence",
]
