"""Tests for safety guards: drive-root rejection, secret file exclusion."""

from __future__ import annotations

from pathlib import Path

import pytest

from mcp_server.safety.guards import (
    SafetyViolationError,
    filter_secret_files,
    is_secret_file,
    sanitize_error,
    validate_target,
)


class TestValidateTarget:
    """Tests for validate_target — drive-root rejection and path validation."""

    def test_rejects_posix_root(self):
        with pytest.raises(SafetyViolationError):
            validate_target("/")

    def test_rejects_windows_drive_root(self):
        with pytest.raises(SafetyViolationError):
            validate_target("C:\\")

    def test_rejects_windows_drive_root_forward_slash(self):
        with pytest.raises(SafetyViolationError):
            validate_target("D:/")


    def test_rejects_empty_string(self):
        with pytest.raises(SafetyViolationError):
            validate_target("")

    def test_accepts_valid_directory(self, tmp_path):
        result = validate_target(str(tmp_path))
        assert isinstance(result, Path)
        assert result == tmp_path.resolve()

    def test_rejects_nonexistent_path(self):
        with pytest.raises(SafetyViolationError):
            validate_target("/nonexistent/path/that/does/not/exist")

    def test_rejects_file_instead_of_directory(self, tmp_path):
        file_path = tmp_path / "some_file.txt"
        file_path.write_text("hello")
        with pytest.raises(SafetyViolationError):
            validate_target(str(file_path))


class TestIsSecretFile:
    """Tests for is_secret_file — secret file detection."""

    def test_env_files(self):
        assert is_secret_file(".env") is True
        assert is_secret_file(".env.local") is True
        assert is_secret_file(".env.production") is True
        assert is_secret_file(".env.staging") is True
        assert is_secret_file(".env.test") is True

    def test_key_files(self):
        assert is_secret_file("id_rsa") is True
        assert is_secret_file("id_ed25519") is True
        assert is_secret_file("id_ecdsa") is True
        assert is_secret_file("id_dsa") is True

    def test_certificate_extensions(self):
        assert is_secret_file("cert.pem") is True
        assert is_secret_file("key.key") is True
        assert is_secret_file("store.p12") is True
        assert is_secret_file("store.pfx") is True
        assert is_secret_file("store.jks") is True
        assert is_secret_file("store.keystore") is True

    def test_non_secret_files(self):
        assert is_secret_file("main.py") is False
        assert is_secret_file("config.json") is False
        assert is_secret_file("README.md") is False
        assert is_secret_file("utils.ts") is False


class TestFilterSecretFiles:
    """Tests for filter_secret_files."""

    def test_removes_secret_files(self, tmp_path):
        files = [
            tmp_path / "main.py",
            tmp_path / ".env",
            tmp_path / "id_rsa",
            tmp_path / "utils.py",
            tmp_path / "cert.pem",
        ]
        for f in files:
            f.touch()

        result = filter_secret_files(files)
        names = {f.name for f in result}
        assert "main.py" in names
        assert "utils.py" in names
        assert ".env" not in names
        assert "id_rsa" not in names
        assert "cert.pem" not in names


class TestSanitizeError:
    """Tests for sanitize_error — error response format."""

    def test_sanitize_error_structure(self):
        err = sanitize_error(ValueError("test error"), "test_invariant")
        assert "error" in err
        assert err["error"]["code"] == "value"
        assert err["error"]["message"] == "test error"
        assert err["error"]["sdat_invariant"] == "test_invariant"

    def test_sanitize_error_no_invariant(self):
        err = sanitize_error(RuntimeError("boom"))
        assert err["error"]["sdat_invariant"] is None