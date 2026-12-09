"""Swift scanner for SDAT — conforms to LanguageScanner protocol.

This module exposes SwiftScanner, which connects directly to the comprehensive
pattern-detection engine in sdat.scanners.swift.
"""

from __future__ import annotations

from .swift import (
    SwiftScanner,
    _scan_swift_evidence,
    _scan_swift_file,
    discover_swift_files,
    extract_swift_evidence,
    extract_swift_signals,
    scan_swift_project,
    scan_swift_project_evidence,
)

__all__ = [
    "SwiftScanner",
    "_scan_swift_evidence",
    "_scan_swift_file",
    "discover_swift_files",
    "extract_swift_evidence",
    "extract_swift_signals",
    "scan_swift_project",
    "scan_swift_project_evidence",
]
