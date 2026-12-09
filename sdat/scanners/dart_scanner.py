"""Dart scanner for SDAT — conforms to LanguageScanner protocol.

This module exposes DartScanner, which connects directly to the comprehensive
pattern-detection engine in sdat.scanners.dart.
"""

from __future__ import annotations

from .dart import (
    DartScanner,
    _scan_dart_evidence,
    _scan_dart_file,
    discover_dart_files,
    extract_dart_evidence,
    extract_dart_signals,
    scan_dart_project,
    scan_dart_project_evidence,
)

__all__ = [
    "DartScanner",
    "_scan_dart_evidence",
    "_scan_dart_file",
    "discover_dart_files",
    "extract_dart_evidence",
    "extract_dart_signals",
    "scan_dart_project",
    "scan_dart_project_evidence",
]
