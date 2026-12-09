"""Dart source file scanner for SDAT.

Reads Dart (.dart) files and produces Signal objects and EvidenceFacts for
system-design concepts across Flutter, shelf, Aqueduct, Angel, http, Dio, GetIt,
Hive, Moor/Floor, Firebase, and related Dart ecosystem patterns.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import List, Set

from sdat.models import (
    EvidenceFact,
    EvidenceKind,
    FileEvidence,
    FileSignals,
    Signal,
    SignalBridge,
    SignalKind,
)

DEFAULT_EXCLUDE_DIRS: Set[str] = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "target",
    "vendor",
    ".dart_tool",
    ".pub",
    "__pycache__",
    ".sdat-cache",
    ".idea",
    ".vscode",
    "bin",
    "obj",
    "coverage",
    ".android",
    ".ios",
}

# ─────────────────────────────────────────────────────────────────────────────
# Pattern definitions — each (concept_id, signal_kind, regex, language_tag, EvidenceKind)
# ─────────────────────────────────────────────────────────────────────────────

# Foundation: Environment Configuration
CONFIG_PATTERNS: List[tuple] = [
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"PlatformEnvironment|Platform\.environment|dotenv|DotEnv|dotenv\.load"),
        "dart",
        EvidenceKind.ENV_VAR,
    ),
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"pubspec\.yaml|pubspec\.lock|yaml|Yaml"),
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"Environment\(|environment\s*\("),
        "dart",
        EvidenceKind.ENV_VAR,
    ),
]

# Foundation: Logging
LOGGING_PATTERNS: List[tuple] = [
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"Logger|logging|print\(|debugPrint\("),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"log\(|Level\.|Logger\("),
        "dart",
        EvidenceKind.CALL,
    ),
]

# Foundation: Caching
CACHING_PATTERNS: List[tuple] = [
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"Hive|hive|Cache|SharedPreferences|get_it|GetIt"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"cacheControl|CachePolicy|diskCache|memoryCache"),
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Foundation: Error Handling
ERROR_HANDLING_PATTERNS: List[tuple] = [
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"\btry\b|\bcatch\b|\bonError\b|onError|throw\s+|catch\s*\("),
        "dart",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"implements\s+Exception|Exception\b|catch\s*\(|on\s+\w+\s+catch"),
        "dart",
        EvidenceKind.ANNOTATION,
    ),
]

# Foundation: Validation
VALIDATION_PATTERNS: List[tuple] = [
    (
        "foundation.validation",
        SignalKind.PRESENCE,
        re.compile(r"validat|Validator|validator|validated|FormField|validator\("),
        "dart",
        EvidenceKind.ANNOTATION,
    ),
]

# Foundation: Authentication
AUTH_PATTERNS: List[tuple] = [
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(
            r"import\s+firebase_auth|FirebaseAuth|google_sign_in|OAuth|JWT|Keychain|secure_storage"
        ),
        "dart",
        EvidenceKind.IMPORT,
    ),
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"signIn|signUp|signInWith|authenticate|login\(|logout\("),
        "dart",
        EvidenceKind.CALL,
    ),
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"bcrypt|password\.hash|hash\(|salt"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Foundation: Authorization
AUTHORIZATION_PATTERNS: List[tuple] = [
    (
        "foundation.authorization",
        SignalKind.PRESENCE,
        re.compile(r"authorize|canAccess|permission|role|isAuthorized|hasPermission"),
        "dart",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
    (
        "foundation.authorization",
        SignalKind.PRESENCE,
        re.compile(r"@requiresAuth|guard.*role|checkPermission|enforce\("),
        "dart",
        EvidenceKind.ANNOTATION,
    ),
]

# Foundation: Rate Limiting
RATE_LIMITING_PATTERNS: List[tuple] = [
    (
        "foundation.rate-limiting",
        SignalKind.PRESENCE,
        re.compile(r"rateLimit|throttle|rate_limiter|TokenBucket|LeakyBucket"),
        "dart",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Foundation: Client-Server & Web Frameworks
CLIENT_SERVER_PATTERNS: List[tuple] = [
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(
            r"import\s+package:shelf|shelf\.(Cascade|Pipeline|Handler)|import\s+package:aqueduct|Aqueduct|import\s+package:angel|Angel\("
        ),
        "dart",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(
            r"import\s+package:http|http\.Client|http\.get|http\.post|import\s+package:dio|Dio\(|dio\."
        ),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"get\(|post\(|put\(|delete\(|route\(|Router\("),
        "dart",
        EvidenceKind.CALL,
    ),
]

# Foundation: OpenAPI
OPENAPI_PATTERNS: List[tuple] = [
    (
        "foundation.openapi",
        SignalKind.PRESENCE,
        re.compile(r"swagger|openapi|OpenAPI|apidoc|retrofit|Retrofit"),
        "dart",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
]

# Data: ORM & Database Access
DATA_ORM_PATTERNS: List[tuple] = [
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(
            r"import\s+package:hive|Hive\b|HiveBox|import\s+package:moor|Moor|import\s+package:floor|Floor|import\s+package:drift|Drift"
        ),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"import\s+package:firebase|FirebaseFirestore|CloudFirestore|Firestore\b"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"import\s+package:sqlflite|sqflite|Database\b|openDatabase"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Data: Migrations
DATA_MIGRATIONS_PATTERNS: List[tuple] = [
    (
        "data.migrations",
        SignalKind.PRESENCE,
        re.compile(
            r"Migration|migrate|createTable|addColumn|dropColumn|schema\.migration|MigrationStrategy"
        ),
        "dart",
        EvidenceKind.MIGRATION,
    ),
    (
        "data.migrations",
        SignalKind.PRESENCE,
        re.compile(r"Migration\(|onCreate|onUpgrade|onDowngrade"),
        "dart",
        EvidenceKind.MIGRATION,
    ),
]

# Data: Indexing
DATA_INDEXING_PATTERNS: List[tuple] = [
    (
        "data.indexing",
        SignalKind.PRESENCE,
        re.compile(r"index|@Index|indexed|unique\(|sortDescriptor|Index"),
        "dart",
        EvidenceKind.SCHEMA_DEF,
    ),
]

# Data: Backup
DATA_BACKUP_PATTERNS: List[tuple] = [
    (
        "data.backup",
        SignalKind.PRESENCE,
        re.compile(r"backup|dump|export\(|save\(|write\(|persist\("),
        "dart",
        EvidenceKind.CALL,
    ),
]

# Security: CORS
SECURITY_CORS_PATTERNS: List[tuple] = [
    (
        "security.cors",
        SignalKind.PRESENCE,
        re.compile(r"CORS|cors|Access-Control-Allow-Origin|corp"),
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Security: Security Headers
SECURITY_HEADERS_PATTERNS: List[tuple] = [
    (
        "security.headers",
        SignalKind.PRESENCE,
        re.compile(
            r"content.security.policy|X-Frame-Options|Strict-Transport-Security|CSP|header\("
        ),
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Security: Dependency Scan
SECURITY_DEPENDENCY_SCAN_PATTERNS: List[tuple] = [
    (
        "security.dependency-scan",
        SignalKind.PRESENCE,
        re.compile(r"pubspec\.yaml|pubspec\.lock|dependency|dependency:|pub outdated|dart pub"),
        "dart",
        EvidenceKind.DEPENDENCY,
    ),
]

# Security: Secrets Management
SECURITY_SECRETS_MANAGEMENT_PATTERNS: List[tuple] = [
    (
        "security.secrets-management",
        SignalKind.PRESENCE,
        re.compile(
            r"flutter_secure_storage|SecureStorage|Keychain|keychain|AWSSecretsManager|SecretsManager|flutter_dotenv"
        ),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "security.secrets-management",
        SignalKind.PRESENCE,
        re.compile(r"Vault|vault|HashiCorp|hashicorp"),
        "dart",
        EvidenceKind.IMPORT,
    ),
]

# Security: HTTPS
SECURITY_HTTPS_PATTERNS: List[tuple] = [
    (
        "security.https",
        SignalKind.PRESENCE,
        re.compile(
            r"https://|TLS|SSL|forceHTTPS|requireSSL|SecurityContext|BadCertificateCallback"
        ),
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Security: Input Sanitization
SECURITY_SANITIZATION_PATTERNS: List[tuple] = [
    (
        "security.sanitization",
        SignalKind.PRESENCE,
        re.compile(
            r"sanitize|escapeHtml|htmlEscape|Uri\.encodeComponent|Uri\.encodeQueryComponent|validator"
        ),
        "dart",
        EvidenceKind.CALL,
    ),
]

# Observability: Metrics
OBS_METRICS_PATTERNS: List[tuple] = [
    (
        "observability.metrics",
        SignalKind.PRESENCE,
        re.compile(
            r"Prometheus|Metrics|Counter|Histogram|Gauge|MetricsKit|firebase_analytics|FirebaseAnalytics"
        ),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Observability: Tracing
OBS_TRACING_PATTERNS: List[tuple] = [
    (
        "observability.tracing",
        SignalKind.PRESENCE,
        re.compile(
            r"OpenTelemetry|opentelemetry|Trace|tracer|span\b|instrument|firebase_performance|FirebasePerformance"
        ),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "observability.tracing",
        SignalKind.PRESENCE,
        re.compile(r"Jaeger|Zipkin|X-Ray|datadog|NewRelic"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Observability: Alerting
OBS_ALERTING_PATTERNS: List[tuple] = [
    (
        "observability.alerting",
        SignalKind.PRESENCE,
        re.compile(
            r"Sentry|sentry|Crashlytics|Firebase|Bugsnag|Rollbar|Instabug|firebase_crashlytics"
        ),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Resilience: Circuit Breaker
RES_CIRCUIT_BREAKER_PATTERNS: List[tuple] = [
    (
        "foundation.circuit-breaker",
        SignalKind.PRESENCE,
        re.compile(r"CircuitBreaker|circuit.breaker|breaker\("),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Resilience: Retries
RES_RETRIES_PATTERNS: List[tuple] = [
    (
        "foundation.retries",
        SignalKind.PRESENCE,
        re.compile(r"retry|retries|Retry|retry\(|backoff|exponentialBackoff|retryWhen"),
        "dart",
        EvidenceKind.CONTROL_FLOW,
    ),
]

# Resilience: Timeouts
RES_TIMEOUTS_PATTERNS: List[tuple] = [
    (
        "foundation.timeouts",
        SignalKind.PRESENCE,
        re.compile(r"timeout|Timeout|timeout\(|Duration|Deadline"),
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Resilience: Dead Letter Queue
RES_DEAD_LETTER_PATTERNS: List[tuple] = [
    (
        "resilience.dead-letter",
        SignalKind.PRESENCE,
        re.compile(r"dead.?letter|dlq|DeadLetter|failed|retryQueue|deadLetter"),
        "dart",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Deployment: Health Checks
DEPLOY_HEALTHCHECKS_PATTERNS: List[tuple] = [
    (
        "deployment.healthchecks",
        SignalKind.PRESENCE,
        re.compile(r"/health|/healthz|/ping|health|healthCheck|healthcheck|status"),
        "dart",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Performance: Connection Pooling
PERF_CONNECTION_POOL_PATTERNS: List[tuple] = [
    (
        "performance.connection-pool",
        SignalKind.PRESENCE,
        re.compile(r"ConnectionPool|connectionPool|poolSize|maxConnections|Pool\("),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Performance: Async & Non-blocking I/O
PERF_ASYNC_PATTERNS: List[tuple] = [
    (
        "performance.async",
        SignalKind.PRESENCE,
        re.compile(r"\basync\b|\bawait\b|Future\b|Stream\b|async\*|StreamController|Isolate\("),
        "dart",
        EvidenceKind.ASYNC_PATTERN,
    ),
    (
        "performance.async",
        SignalKind.PRESENCE,
        re.compile(r"rxdart|RxDart|Observable|Subject\b|StreamTransformer"),
        "dart",
        EvidenceKind.CONCURRENCY,
    ),
]

# Performance: Pagination
PERF_PAGINATION_PATTERNS: List[tuple] = [
    (
        "performance.pagination",
        SignalKind.PRESENCE,
        re.compile(r"paginate|page|pageSize|offset|limit\(|cursor|Pagination"),
        "dart",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Streaming: Message Broker
STREAM_MSG_BROKER_PATTERNS: List[tuple] = [
    (
        "streaming.message-broker",
        SignalKind.PRESENCE,
        re.compile(r"Kafka|kafka|RabbitMQ|rabbitmq|Stream\b|streaming|BroadcastStream"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Streaming: WebSockets
STREAM_WEBSOCKETS_PATTERNS: List[tuple] = [
    (
        "streaming.websockets",
        SignalKind.PRESENCE,
        re.compile(r"WebSocket|webSocket|IOWebSocketChannel|web_socket_channel|Stomp|StompClient"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# UX: Accessibility (a11y)
UX_ACCESSIBILITY_PATTERNS: List[tuple] = [
    (
        "ux.accessibility",
        SignalKind.PRESENCE,
        re.compile(
            r"accessibility|Semantics|semantics|accessibilityLabel|accessibilityHint|a11y|aria-|ExcludeSemantics"
        ),
        "dart",
        EvidenceKind.ANNOTATION,
    ),
]

# Integration: GraphQL
INTEG_GRAPHQL_PATTERNS: List[tuple] = [
    (
        "integration.graphql",
        SignalKind.PRESENCE,
        re.compile(r"GraphQL|graphql|graphql_flutter|GraphQLClient|graphql_client|Apollo|apollo"),
        "dart",
        EvidenceKind.INSTANTIATION,
    ),
]

# Integration: Webhooks
INTEG_WEBHOOKS_PATTERNS: List[tuple] = [
    (
        "integration.webhooks",
        SignalKind.PRESENCE,
        re.compile(r"webhook|webhookCallback|webhook_url|stripe|github.*webhook"),
        "dart",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Misconfiguration patterns
EMPTY_CATCH_RE = re.compile(r"\bcatch\s*\(\s*\w*\s*\)\s*\{\s*\}")
HARDCODED_SECRET_RE = re.compile(
    r"(?:api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
    re.IGNORECASE,
)

MISCONFIG_PATTERNS: List[tuple] = [
    (
        "foundation.error-handling",
        SignalKind.WEAKNESS,
        EMPTY_CATCH_RE,
        "dart",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "security.cors",
        SignalKind.WEAKNESS,
        re.compile(r"origin\s*:\s*['\"]\*['\"]|Access-Control-Allow-Origin.*\*"),
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
    (
        "security.secrets-management",
        SignalKind.WEAKNESS,
        HARDCODED_SECRET_RE,
        "dart",
        EvidenceKind.CONFIG_KEY,
    ),
]

# ─────────────────────────────────────────────────────────────────────────────
# Concept groups for absence checking
# ─────────────────────────────────────────────────────────────────────────────

CONCEPT_GROUPS: list[tuple] = [
    ("foundation.config", CONFIG_PATTERNS),
    ("foundation.logging", LOGGING_PATTERNS),
    ("foundation.caching", CACHING_PATTERNS),
    ("foundation.error-handling", ERROR_HANDLING_PATTERNS),
    ("foundation.validation", VALIDATION_PATTERNS),
    ("foundation.auth", AUTH_PATTERNS),
    ("foundation.authorization", AUTHORIZATION_PATTERNS),
    ("foundation.rate-limiting", RATE_LIMITING_PATTERNS),
    ("foundation.client-server", CLIENT_SERVER_PATTERNS),
    ("foundation.openapi", OPENAPI_PATTERNS),
    ("data.orm", DATA_ORM_PATTERNS),
    ("data.migrations", DATA_MIGRATIONS_PATTERNS),
    ("data.indexing", DATA_INDEXING_PATTERNS),
    ("data.backup", DATA_BACKUP_PATTERNS),
    ("security.cors", SECURITY_CORS_PATTERNS),
    ("security.headers", SECURITY_HEADERS_PATTERNS),
    ("security.dependency-scan", SECURITY_DEPENDENCY_SCAN_PATTERNS),
    ("security.secrets-management", SECURITY_SECRETS_MANAGEMENT_PATTERNS),
    ("security.https", SECURITY_HTTPS_PATTERNS),
    ("security.sanitization", SECURITY_SANITIZATION_PATTERNS),
    ("observability.metrics", OBS_METRICS_PATTERNS),
    ("observability.tracing", OBS_TRACING_PATTERNS),
    ("observability.alerting", OBS_ALERTING_PATTERNS),
    ("foundation.circuit-breaker", RES_CIRCUIT_BREAKER_PATTERNS),
    ("foundation.retries", RES_RETRIES_PATTERNS),
    ("foundation.timeouts", RES_TIMEOUTS_PATTERNS),
    ("resilience.dead-letter", RES_DEAD_LETTER_PATTERNS),
    ("deployment.healthchecks", DEPLOY_HEALTHCHECKS_PATTERNS),
    ("performance.connection-pool", PERF_CONNECTION_POOL_PATTERNS),
    ("performance.async", PERF_ASYNC_PATTERNS),
    ("performance.pagination", PERF_PAGINATION_PATTERNS),
    ("streaming.message-broker", STREAM_MSG_BROKER_PATTERNS),
    ("streaming.websockets", STREAM_WEBSOCKETS_PATTERNS),
    ("ux.accessibility", UX_ACCESSIBILITY_PATTERNS),
    ("integration.graphql", INTEG_GRAPHQL_PATTERNS),
    ("integration.webhooks", INTEG_WEBHOOKS_PATTERNS),
]


def _extract_dart_scope(lines: list[str], line_idx: int) -> str | None:
    """Find enclosing class, mixin, enum, or method definition."""
    cls_re = re.compile(r"^\s*(?:abstract\s+)?class\s+([A-Za-z_]\w*)")
    mixin_re = re.compile(r"^\s*mixin\s+([A-Za-z_]\w*)")
    enm_re = re.compile(r"^\s*enum\s+([A-Za-z_]\w*)")
    ext_re = re.compile(r"^\s*extension\s+([A-Za-z_]\w*)")
    fn_re = re.compile(
        r"^\s*(?:static\s+)?(?:Future|Stream|void|int|String|bool|double|dynamic|num)\s+([A-Za-z_]\w*)\s*\("
    )
    for idx in range(line_idx, -1, -1):
        line = lines[idx]
        for regex, label in (
            (cls_re, "class"),
            (mixin_re, "mixin"),
            (enm_re, "enum"),
            (ext_re, None),
        ):
            m = regex.match(line)
            if m:
                return f"{label} {m.group(1)}" if label else m.group(1)
        m = fn_re.match(line)
        if m:
            return m.group(1)
    return None


# ─────────────────────────────────────────────────────────────────────────────
# File discovery
# ─────────────────────────────────────────────────────────────────────────────

SUPPORTED_EXTENSIONS = {".dart"}


def discover_dart_files(
    root: Path | str,
    exclude_dirs: Set[str] | None = None,
) -> List[Path]:
    """Find all Dart files under root."""
    if exclude_dirs is None:
        exclude_dirs = DEFAULT_EXCLUDE_DIRS
    base = Path(root)
    if not base.exists() or not base.is_dir():
        return []
    found: List[Path] = []
    for path in base.rglob("*"):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            parts = set(path.parts)
            if not (parts & exclude_dirs):
                found.append(path)
    return sorted(found)


# ─────────────────────────────────────────────────────────────────────────────
# Phase 1: Legacy Signal scan
# ─────────────────────────────────────────────────────────────────────────────


def _scan_dart_file(file_path: Path) -> List[Signal]:
    """Scan a single Dart file and return all signals found."""
    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    lines = content.splitlines()
    signals: List[Signal] = []

    for concept_id, kind, pattern, _lang, _ev_kind in CONCEPT_GROUPS:
        for idx, line in enumerate(lines, start=1):
            if pattern.search(line):
                signals.append(
                    Signal(
                        concept_id=concept_id,
                        kind=kind,
                        file_path=file_path,
                        line_range=(idx, idx),
                        evidence=line.strip()[:200],
                        confidence=0.75,
                        metadata={"language": "dart"},
                    )
                )

    for concept_id, kind, pattern, _lang, _ev_kind in MISCONFIG_PATTERNS:
        for idx, line in enumerate(lines, start=1):
            if pattern.search(line):
                signals.append(
                    Signal(
                        concept_id=concept_id,
                        kind=kind,
                        file_path=file_path,
                        line_range=(idx, idx),
                        evidence=f"[WEAKNESS] {line.strip()[:250]}",
                        confidence=0.65,
                        metadata={"language": "dart", "type": "misconfiguration"},
                    )
                )

    return signals


def scan_dart_project(
    target_root: str | Path,
    exclude_dirs: Set[str] | None = None,
) -> List[FileSignals]:
    """Scan a Dart project and return FileSignals per file (legacy)."""
    files = discover_dart_files(target_root, exclude_dirs=exclude_dirs)
    results: List[FileSignals] = []
    for f in files:
        sigs = _scan_dart_file(f)
        if sigs:
            results.append(FileSignals(file=str(f), signals=sigs))
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Phase 2.5: Structural EvidenceFact extraction for Dart
# ─────────────────────────────────────────────────────────────────────────────

DART_IMPORT_RE = re.compile(r"import\s+['\"]([^'\"]+)['\"]")
DART_EXPORT_RE = re.compile(r"export\s+['\"]([^'\"]+)['\"]")
DART_CLASS_RE = re.compile(
    r"(?:abstract\s+)?class\s+([A-Za-z_]\w*)(?:\s*(?:extends|implements|with)\s+([A-Za-z_,\s\w<>\.]+))?"
)
DART_ENUM_RE = re.compile(
    r"enum\s+([A-Za-z_]\w*)(?:\s*(?:extends|implements|with)\s+([A-Za-z_,\s\w<>\.]+))?"
)
DART_FUNC_RE = re.compile(
    r"(?:static\s+)?(?:Future|Stream|void|int|String|bool|double|num|dynamic)\s+([A-Za-z_]\w*[!?]?)\s*\("
)
DART_ENV_RE = re.compile(
    r"Platform\.environment\[['\"]([A-Za-z_]\w*)['\"]\]|PlatformEnvironment\.environment\[['\"]([A-Za-z_]\w*)['\"]\]"
)


def _line_range(content: str, start_idx: int, end_idx: int) -> tuple[int, int]:
    """Convert character offsets to a 1-based inclusive line range."""
    l_start = content[:start_idx].count("\n") + 1
    l_end = content[:end_idx].count("\n") + 1
    return (l_start, l_end)


def _scan_dart_evidence(file_path: Path) -> List[EvidenceFact]:
    """Scan a single Dart source file and return native EvidenceFacts."""
    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    facts: List[EvidenceFact] = []
    lang = "dart"

    detected_framework: str | None = None
    if "flutter" in content.lower():
        detected_framework = "flutter"
    elif "shelf" in content.lower():
        detected_framework = "shelf"
    elif "aqueduct" in content.lower():
        detected_framework = "aqueduct"
    elif "angel" in content.lower():
        detected_framework = "angel"

    detected_library: str | None = None
    if "hive" in content.lower():
        detected_library = "hive"
    elif "sqflite" in content.lower():
        detected_library = "sqflite"
    elif "floor" in content.lower():
        detected_library = "floor"
    elif "drift" in content.lower():
        detected_library = "drift"
    elif "firebase" in content.lower():
        detected_library = "firebase"
    elif "get_it" in content.lower():
        detected_library = "get_it"

    # 1. Imports / exports
    for regex in (DART_IMPORT_RE, DART_EXPORT_RE):
        for m in regex.finditer(content):
            mod = m.group(1)
            lr = _line_range(content, m.start(), m.end())
            facts.append(
                EvidenceFact(
                    kind=EvidenceKind.IMPORT,
                    subject=mod,
                    language=lang,
                    file_path=file_path,
                    line_range=lr,
                    snippet=m.group(0)[:200],
                    library=mod.split("/")[-1].split(".")[0] if "/" in mod else mod.split(".")[0],
                    extraction_confidence=1.0,
                )
            )

    # 2. Class / enum definitions
    for regex, kind in (
        (DART_CLASS_RE, EvidenceKind.INHERITANCE),
        (DART_ENUM_RE, EvidenceKind.ARCHITECTURE_PATTERN),
    ):
        for m in regex.finditer(content):
            name = m.group(1)
            parent = m.group(2)
            lr = _line_range(content, m.start(), m.end())
            facts.append(
                EvidenceFact(
                    kind=kind,
                    subject=name,
                    language=lang,
                    file_path=file_path,
                    line_range=lr,
                    snippet=m.group(0)[:200],
                    parent_symbol=parent.strip() if parent else None,
                    framework=detected_framework,
                    library=detected_library,
                    extraction_confidence=1.0,
                )
            )

    # 3. Function / method definitions
    for m in DART_FUNC_RE.finditer(content):
        name = m.group(1)
        lr = _line_range(content, m.start(), m.end())
        facts.append(
            EvidenceFact(
                kind=EvidenceKind.CALL,
                subject=name,
                language=lang,
                file_path=file_path,
                line_range=lr,
                snippet=m.group(0)[:200],
                extraction_confidence=1.0,
            )
        )

    # 4. Environment variables
    for m in DART_ENV_RE.finditer(content):
        var_name = m.group(1) or m.group(2) or ""
        lr = _line_range(content, m.start(), m.end())
        facts.append(
            EvidenceFact(
                kind=EvidenceKind.ENV_VAR,
                subject=var_name,
                language=lang,
                file_path=file_path,
                line_range=lr,
                snippet=m.group(0)[:200],
                value_observed=None,
                extraction_confidence=1.0,
            )
        )

    # 5. Bridge legacy signals into facts
    legacy_sigs = _scan_dart_file(file_path)
    for sig in legacy_sigs:
        if sig.kind != SignalKind.ABSENCE:
            fact = SignalBridge.to_evidence_fact(sig)
            if not any(
                f.file_path == fact.file_path
                and f.line_range == fact.line_range
                and f.subject == fact.subject
                for f in facts
            ):
                facts.append(fact)

    return facts


# ─────────────────────────────────────────────────────────────────────────────
# Project-level EvidenceFact scanning
# ─────────────────────────────────────────────────────────────────────────────


def scan_dart_project_evidence(
    target_root: str | Path,
    exclude_dirs: Set[str] | None = None,
) -> List[FileEvidence]:
    """Scan a Dart project and return FileEvidence per file."""
    files = discover_dart_files(target_root, exclude_dirs=exclude_dirs)
    results: List[FileEvidence] = []
    for f in files:
        facts = _scan_dart_evidence(f)
        if facts:
            results.append(FileEvidence(file=str(f), facts=tuple(facts)))
    return results


def extract_dart_evidence(files: List[Path]) -> List[EvidenceFact]:
    """Extract concept-agnostic EvidenceFacts from a list of Dart files."""
    all_facts: List[EvidenceFact] = []
    for f in files:
        all_facts.extend(_scan_dart_evidence(f))
    return all_facts


def extract_dart_signals(files: List[Path]) -> List[Signal]:
    """Extract signals from a list of Dart files."""
    all_signals: List[Signal] = []
    for f in files:
        all_signals.extend(_scan_dart_file(f))
    return all_signals


# ─────────────────────────────────────────────────────────────────────────────
# Official DartScanner conforming to LanguageScanner protocol
# ─────────────────────────────────────────────────────────────────────────────


class DartScanner:
    """Authoritative Dart source code scanner for SDAT.

    Scans Dart codebases for system design patterns, presence/absence signals,
    and architectural smells across Flutter, shelf, Aqueduct, Angel, http, Dio,
    GetIt, Hive, Moor/Floor, Firebase, and related Dart ecosystem libraries.
    Conforms to the LanguageScanner protocol.
    """

    language_id: str = "dart"
    file_extensions: tuple[str, ...] = (".dart",)

    def discover_files(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[Path]:
        """Walk root and return discovered Dart source files."""
        return discover_dart_files(root, exclude_dirs=exclude_dirs)

    # Phase 2.5 Common Evidence Model
    def scan_file_evidence(self, file_path: Path | str) -> List[EvidenceFact]:
        """Scan a single Dart file and return native EvidenceFacts."""
        return _scan_dart_evidence(Path(file_path))

    def extract_evidence(self, files: List[Path]) -> List[EvidenceFact]:
        """Extract concept-agnostic EvidenceFacts from a list of Dart files."""
        return extract_dart_evidence(files)

    def scan_project_evidence(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[FileEvidence]:
        """Scan an entire project directory and return FileEvidence per file."""
        return scan_dart_project_evidence(root, exclude_dirs=exclude_dirs)

    # Legacy Signal Protocol (backward compatibility)
    def scan_file(self, file_path: Path | str) -> List[Signal]:
        """Scan a single Dart file and return all detected signals."""
        return _scan_dart_file(Path(file_path))

    def extract_signals(self, files: List[Path]) -> List[Signal]:
        """Extract signals from a list of Dart files."""
        return extract_dart_signals(files)

    def scan_project(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[FileSignals]:
        """Scan an entire project directory and return FileSignals per file."""
        return scan_dart_project(root, exclude_dirs=exclude_dirs)
