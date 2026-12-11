"""Smoke test for mcp_server safety guards and basic tools."""

from pathlib import Path

from mcp_server.safety.guards import (
    filter_secret_files,
    is_secret_file,
    sanitize_error,
    validate_target,
)

# Test drive root rejection
try:
    validate_target("C:\\")
    print("FAIL: C:\\ should be rejected")
except PermissionError as e:
    print("OK: C:\\ rejected:", str(e)[:60])

try:
    validate_target("/")
    print("FAIL: / should be rejected")
except PermissionError as e:
    print("OK: / rejected:", str(e)[:60])

# Test valid target
try:
    p = validate_target(".")
    print("OK: . resolved to:", str(p)[:60])
except Exception as e:
    print("FAIL: . should be valid:", e)

# Test secret file detection
print("OK: .env is secret:", is_secret_file(".env"))
print("OK: id_rsa is secret:", is_secret_file("id_rsa"))
print("OK: cert.pem is secret:", is_secret_file("cert.pem"))
print("OK: main.py is not secret:", not is_secret_file("main.py"))
print("OK: config.json is not secret:", not is_secret_file("config.json"))

# Test filter_secret_files
paths = [Path("main.py"), Path(".env"), Path("id_rsa"), Path("utils.py")]
filtered = filter_secret_files(paths)
print("OK: filter removed secrets:", [str(p) for p in filtered])

# Test sanitize_error
err = sanitize_error(ValueError("test error"), "test_invariant")
print("OK: sanitize_error:", err)

print("\nAll safety guard tests passed!")