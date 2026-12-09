"""Swift source file scanner for SDAT.

Reads Swift (.swift) files and produces Signal objects and EvidenceFacts for
system-design concepts across Vapor, Kitura, Alamofire, URLSession, Combine,
SwiftUI, CoreData, Realm, and related Swift ecosystem patterns.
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
    ".build",
    "DerivedData",
    ".swiftpm",
    "Pods",
    ".symlinks",
    "__pycache__",
    ".sdat-cache",
    ".idea",
    ".vscode",
    "bin",
    "obj",
    "coverage",
}

# ─────────────────────────────────────────────────────────────────────────────
# Pattern definitions — each (concept_id, signal_kind, regex, language_tag, EvidenceKind)
# ─────────────────────────────────────────────────────────────────────────────

# Foundation: Environment Configuration
CONFIG_PATTERNS: List[tuple] = [
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(
            r"ProcessInfo\.processInfo\.environment|Bundle\.main\.objectForInfoDictionary|UserDefaults\.standard"
        ),
        "swift",
        EvidenceKind.ENV_VAR,
    ),
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"info\.plist|Info\.plist|CFBundle|NSAppTransportSecurity"),
        "swift",
        EvidenceKind.CONFIG_KEY,
    ),
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"let\s+[A-Za-z_]\w*\s*=\s*ProcessInfo|env\(|Environment\."),
        "swift",
        EvidenceKind.ENV_VAR,
    ),
]

# Foundation: Logging
LOGGING_PATTERNS: List[tuple] = [
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"os\.log|OSLog|Logger\.|swift-log|Logging\."),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"print\(|NSLog\(|fputs\(|stderr"),
        "swift",
        EvidenceKind.CALL,
    ),
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"Logger\(|subsystem:|category:"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Foundation: Caching
CACHING_PATTERNS: List[tuple] = [
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"NSCache|URLCache|UserDefaults\.standard|cache\s*\("),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]redis['\"]|Redis|redis-rb|redis-client"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"diskCache|memoryCache|CachePolicy|cacheControl"),
        "swift",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Foundation: Error Handling
ERROR_HANDLING_PATTERNS: List[tuple] = [
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"\btry\b|\bcatch\b|\bthrow\b|\bthrows\b|do\s*\{"),
        "swift",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"Error\s*:\s*\w+|enum\s+\w*Error|LocalizedError|CustomNSError"),
        "swift",
        EvidenceKind.ANNOTATION,
    ),
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"guard\s+let|guard\s+else|fatalError|precondition\("),
        "swift",
        EvidenceKind.CONTROL_FLOW,
    ),
]

# Foundation: Validation
VALIDATION_PATTERNS: List[tuple] = [
    (
        "foundation.validation",
        SignalKind.PRESENCE,
        re.compile(r"validates|Validator|validation|@validated|validated\(|Validator\("),
        "swift",
        EvidenceKind.ANNOTATION,
    ),
]

# Foundation: Authentication
AUTH_PATTERNS: List[tuple] = [
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(
            r"import\s+AuthenticationServices|ASAuthorization|OAuth|JWT|Keychain|SecureEnclave"
        ),
        "swift",
        EvidenceKind.IMPORT,
    ),
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"BCrypt|bcrypt|password\.hash|hash\(|salt"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"signIn|signUp|authenticate|login\(|logout\("),
        "swift",
        EvidenceKind.CALL,
    ),
]

# Foundation: Authorization
AUTHORIZATION_PATTERNS: List[tuple] = [
    (
        "foundation.authorization",
        SignalKind.PRESENCE,
        re.compile(r"authorize|canAccess|permission|role|isAuthorized|hasPermission"),
        "swift",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
    (
        "foundation.authorization",
        SignalKind.PRESENCE,
        re.compile(r"@requiresAuth|guard.*role|checkPermission|enforce\("),
        "swift",
        EvidenceKind.ANNOTATION,
    ),
]

# Foundation: Rate Limiting
RATE_LIMITING_PATTERNS: List[tuple] = [
    (
        "foundation.rate-limiting",
        SignalKind.PRESENCE,
        re.compile(r"rateLimit|throttle|rate_limiter|TokenBucket|LeakyBucket"),
        "swift",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Foundation: Client-Server & Web Frameworks
CLIENT_SERVER_PATTERNS: List[tuple] = [
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"import\s+Vapor|Vapor\.|Application\(|Router\(|Route\("),
        "swift",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"import\s+Kitura|Kitura\.|Router\(|add\(|get\(|post\("),
        "swift",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"import\s+Alamofire|Alamofire\.|Session\.|request\(|URLSession\("),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"URLSession|URLRequest|dataTask|resume\(|URLComponents"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Foundation: OpenAPI
OPENAPI_PATTERNS: List[tuple] = [
    (
        "foundation.openapi",
        SignalKind.PRESENCE,
        re.compile(r"swagger|openapi|OpenAPI|apidoc"),
        "swift",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
]

# Data: ORM & Database Access
DATA_ORM_PATTERNS: List[tuple] = [
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(
            r"import\s+CoreData|CoreData\.|NSManagedObject|NSPersistentContainer|NSFetchRequest"
        ),
        "swift",
        EvidenceKind.INHERITANCE,
    ),
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"import\s+Realm|Realm\.|RealmSwift|Object\b|List<|Realm\s*\("),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"import\s+SQLite|SQLite\.|GRDB|Database\.|Connection\("),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"import\s+Fluent|Fluent\.|Model\b|Field\(|@Field"),
        "swift",
        EvidenceKind.INHERITANCE,
    ),
]

# Data: Migrations
DATA_MIGRATIONS_PATTERNS: List[tuple] = [
    (
        "data.migrations",
        SignalKind.PRESENCE,
        re.compile(r"Migration|migrate|createTable|addColumn|dropColumn|schema\.migration"),
        "swift",
        EvidenceKind.MIGRATION,
    ),
    (
        "data.migrations",
        SignalKind.PRESENCE,
        re.compile(r"Migration\(|prepare\(|revert\(|MigrationStep"),
        "swift",
        EvidenceKind.MIGRATION,
    ),
]

# Data: Indexing
DATA_INDEXING_PATTERNS: List[tuple] = [
    (
        "data.indexing",
        SignalKind.PRESENCE,
        re.compile(r"index|@Index|indexed|unique\(|sortDescriptor"),
        "swift",
        EvidenceKind.SCHEMA_DEF,
    ),
]

# Data: Backup
DATA_BACKUP_PATTERNS: List[tuple] = [
    (
        "data.backup",
        SignalKind.PRESENCE,
        re.compile(r"backup|dump|export\(|save\(|write\(|persist\("),
        "swift",
        EvidenceKind.CALL,
    ),
]

# Security: CORS
SECURITY_CORS_PATTERNS: List[tuple] = [
    (
        "security.cors",
        SignalKind.PRESENCE,
        re.compile(r"CORS|cors|Access-Control-Allow-Origin|corp"),
        "swift",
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
        "swift",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Security: Dependency Scan
SECURITY_DEPENDENCY_SCAN_PATTERNS: List[tuple] = [
    (
        "security.dependency-scan",
        SignalKind.PRESENCE,
        re.compile(
            r"bundler-audit|swiftlint|swiftformat|dependency|Package\.resolved|Package\.swift"
        ),
        "swift",
        EvidenceKind.DEPENDENCY,
    ),
]

# Security: Secrets Management
SECURITY_SECRETS_MANAGEMENT_PATTERNS: List[tuple] = [
    (
        "security.secrets-management",
        SignalKind.PRESENCE,
        re.compile(r"Keychain|keychain|SecItem|KeychainAccess|AWSSecretsManager|SecretsManager"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "security.secrets-management",
        SignalKind.PRESENCE,
        re.compile(r"Vault|vault|HashiCorp|hashicorp"),
        "swift",
        EvidenceKind.IMPORT,
    ),
]

# Security: HTTPS
SECURITY_HTTPS_PATTERNS: List[tuple] = [
    (
        "security.https",
        SignalKind.PRESENCE,
        re.compile(
            r"https://|TLS|SSL|forceHTTPS|requireSSL|AppTransportSecurity|NSAppTransportSecurity"
        ),
        "swift",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Security: Input Sanitization
SECURITY_SANITIZATION_PATTERNS: List[tuple] = [
    (
        "security.sanitization",
        SignalKind.PRESENCE,
        re.compile(
            r"sanitize|escaping|htmlEscape|addingPercentEncoding|removingPercentEncoding|validator"
        ),
        "swift",
        EvidenceKind.CALL,
    ),
]

# Observability: Metrics
OBS_METRICS_PATTERNS: List[tuple] = [
    (
        "observability.metrics",
        SignalKind.PRESENCE,
        re.compile(r"Prometheus|Metrics|Counter|Histogram|Gauge|MetricsKit|os_signpost"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Observability: Tracing
OBS_TRACING_PATTERNS: List[tuple] = [
    (
        "observability.tracing",
        SignalKind.PRESENCE,
        re.compile(r"OpenTelemetry|opentelemetry|Trace|tracer|span\b|instrument"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "observability.tracing",
        SignalKind.PRESENCE,
        re.compile(r"Jaeger|Zipkin|X-Ray|datadog|NewRelic"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Observability: Alerting
OBS_ALERTING_PATTERNS: List[tuple] = [
    (
        "observability.alerting",
        SignalKind.PRESENCE,
        re.compile(r"Sentry|sentry|Crashlytics|Firebase|Bugsnag|Rollbar|Instabug"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Resilience: Circuit Breaker
RES_CIRCUIT_BREAKER_PATTERNS: List[tuple] = [
    (
        "foundation.circuit-breaker",
        SignalKind.PRESENCE,
        re.compile(r"CircuitBreaker|circuit.breaker|CircuitBox|breaker\("),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Resilience: Retries
RES_RETRIES_PATTERNS: List[tuple] = [
    (
        "foundation.retries",
        SignalKind.PRESENCE,
        re.compile(r"retry|retries|Retry|retry\(|backoff|exponentialBackoff"),
        "swift",
        EvidenceKind.CONTROL_FLOW,
    ),
]

# Resilience: Timeouts
RES_TIMEOUTS_PATTERNS: List[tuple] = [
    (
        "foundation.timeouts",
        SignalKind.PRESENCE,
        re.compile(r"timeout|Timeout|timeout\(|interval|deadline|DispatchWallTime"),
        "swift",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Resilience: Dead Letter Queue
RES_DEAD_LETTER_PATTERNS: List[tuple] = [
    (
        "resilience.dead-letter",
        SignalKind.PRESENCE,
        re.compile(r"dead.?letter|dlq|DeadLetter|failed|retryQueue|deadLetter"),
        "swift",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Deployment: Health Checks
DEPLOY_HEALTHCHECKS_PATTERNS: List[tuple] = [
    (
        "deployment.healthchecks",
        SignalKind.PRESENCE,
        re.compile(r"/health|/healthz|/ping|health|healthCheck|healthcheck|status"),
        "swift",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Performance: Connection Pooling
PERF_CONNECTION_POOL_PATTERNS: List[tuple] = [
    (
        "performance.connection-pool",
        SignalKind.PRESENCE,
        re.compile(r"ConnectionPool|connectionPool|poolSize|maxConnections|Pool\("),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Performance: Async & Non-blocking I/O
PERF_ASYNC_PATTERNS: List[tuple] = [
    (
        "performance.async",
        SignalKind.PRESENCE,
        re.compile(
            r"\basync\b|\bawait\b|Task\(|async\s+let|DispatchQueue|DispatchGroup|DispatchSource"
        ),
        "swift",
        EvidenceKind.ASYNC_PATTERN,
    ),
    (
        "performance.async",
        SignalKind.PRESENCE,
        re.compile(r"Combine|Publisher|AnyPublisher|CombinePublisher|sink\(|receive\(|flatMap"),
        "swift",
        EvidenceKind.CONCURRENCY,
    ),
]

# Performance: Pagination
PERF_PAGINATION_PATTERNS: List[tuple] = [
    (
        "performance.pagination",
        SignalKind.PRESENCE,
        re.compile(r"paginate|page|pageSize|offset|limit\(|cursor|Pagination"),
        "swift",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Streaming: Message Broker
STREAM_MSG_BROKER_PATTERNS: List[tuple] = [
    (
        "streaming.message-broker",
        SignalKind.PRESENCE,
        re.compile(r"Kafka|kafka|RabbitMQ|rabbitmq|NSStream|Stream\b|streaming|Publisher"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Streaming: WebSockets
STREAM_WEBSOCKETS_PATTERNS: List[tuple] = [
    (
        "streaming.websockets",
        SignalKind.PRESENCE,
        re.compile(r"WebSocket|webSocket|URLSessionWebSocketTask|Starscream|SocketIO"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# UX: Accessibility (a11y)
UX_ACCESSIBILITY_PATTERNS: List[tuple] = [
    (
        "ux.accessibility",
        SignalKind.PRESENCE,
        re.compile(
            r"accessibility|accessibilityLabel|accessibilityHint|UIAccessibility|a11y|aria-"
        ),
        "swift",
        EvidenceKind.ANNOTATION,
    ),
]

# Integration: GraphQL
INTEG_GRAPHQL_PATTERNS: List[tuple] = [
    (
        "integration.graphql",
        SignalKind.PRESENCE,
        re.compile(r"GraphQL|graphql|Apollo|apollo|graphql_client|GraphQLClient"),
        "swift",
        EvidenceKind.INSTANTIATION,
    ),
]

# Integration: Webhooks
INTEG_WEBHOOKS_PATTERNS: List[tuple] = [
    (
        "integration.webhooks",
        SignalKind.PRESENCE,
        re.compile(r"webhook|webhookCallback|webhook_url|stripe|github.*webhook"),
        "swift",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Misconfiguration patterns
EMPTY_CATCH_RE = re.compile(r"\bcatch\s*\{\s*\}")
HARDCODED_SECRET_RE = re.compile(
    r"(?:api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
    re.IGNORECASE,
)

MISCONFIG_PATTERNS: List[tuple] = [
    (
        "foundation.error-handling",
        SignalKind.WEAKNESS,
        EMPTY_CATCH_RE,
        "swift",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "security.cors",
        SignalKind.WEAKNESS,
        re.compile(r"origin\s*:\s*['\"]\*['\"]|Access-Control-Allow-Origin.*\*"),
        "swift",
        EvidenceKind.CONFIG_KEY,
    ),
    (
        "security.secrets-management",
        SignalKind.WEAKNESS,
        HARDCODED_SECRET_RE,
        "swift",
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


def _extract_swift_scope(lines: list[str], line_idx: int) -> str | None:
    """Find enclosing class, struct, enum, actor, or func definition."""
    cls_re = re.compile(
        r"^\s*(?:public|internal|private|fileprivate|static|final)?\s*class\s+([A-Za-z_]\w*)"
    )
    str_re = re.compile(
        r"^\s*(?:public|internal|private|fileprivate|static|final)?\s*struct\s+([A-Za-z_]\w*)"
    )
    enm_re = re.compile(r"^\s*(?:public|internal|private|fileprivate)?\s*enum\s+([A-Za-z_]\w*)")
    act_re = re.compile(r"^\s*(?:public|internal|private|fileprivate)?\s*actor\s+([A-Za-z_]\w*)")
    fn_re = re.compile(
        r"^\s*(?:public|internal|private|fileprivate|static|final)?\s*(?:mutating\s+)?func\s+([A-Za-z_]\w*)"
    )
    for idx in range(line_idx, -1, -1):
        line = lines[idx]
        for regex, label in (
            (cls_re, "class"),
            (str_re, "struct"),
            (enm_re, "enum"),
            (act_re, "actor"),
            (fn_re, None),
        ):
            m = regex.match(line)
            if m:
                return f"{label} {m.group(1)}" if label else m.group(1)
    return None


# ─────────────────────────────────────────────────────────────────────────────
# File discovery
# ─────────────────────────────────────────────────────────────────────────────

SUPPORTED_EXTENSIONS = {".swift"}


def discover_swift_files(
    root: Path | str,
    exclude_dirs: Set[str] | None = None,
) -> List[Path]:
    """Find all Swift files under root."""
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


def _scan_swift_file(file_path: Path) -> List[Signal]:
    """Scan a single Swift file and return all signals found."""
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
                        metadata={"language": "swift"},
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
                        metadata={"language": "swift", "type": "misconfiguration"},
                    )
                )

    return signals


def scan_swift_project(
    target_root: str | Path,
    exclude_dirs: Set[str] | None = None,
) -> List[FileSignals]:
    """Scan a Swift project and return FileSignals per file (legacy)."""
    files = discover_swift_files(target_root, exclude_dirs=exclude_dirs)
    results: List[FileSignals] = []
    for f in files:
        sigs = _scan_swift_file(f)
        if sigs:
            results.append(FileSignals(file=str(f), signals=sigs))
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Phase 2.5: Structural EvidenceFact extraction for Swift
# ─────────────────────────────────────────────────────────────────────────────

SWIFT_IMPORT_RE = re.compile(r"import\s+([A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*)")
SWIFT_CLASS_RE = re.compile(r"class\s+([A-Za-z_]\w*)(?:\s*:\s*([A-Za-z_,\s\w<>\.]+))?")
SWIFT_STRUCT_RE = re.compile(r"struct\s+([A-Za-z_]\w*)(?:\s*:\s*([A-Za-z_,\s\w<>\.]+))?")
SWIFT_ENUM_RE = re.compile(r"enum\s+([A-Za-z_]\w*)(?:\s*:\s*([A-Za-z_,\s\w<>\.]+))?")
SWIFT_FUNC_RE = re.compile(r"func\s+([A-Za-z_]\w*[!?]?)")
SWIFT_ENV_RE = re.compile(
    r"ProcessInfo\.processInfo\.environment\[['\"]([A-Z0-9_]+)['\"]\]|UserDefaults\.standard\.(?:string|object)(?:forKey|Value)\s*\(['\"]([A-Za-z_]\w*)['\"]\)"
)


def _line_range(content: str, start_idx: int, end_idx: int) -> tuple[int, int]:
    """Convert character offsets to a 1-based inclusive line range."""
    l_start = content[:start_idx].count("\n") + 1
    l_end = content[:end_idx].count("\n") + 1
    return (l_start, l_end)


def _scan_swift_evidence(file_path: Path) -> List[EvidenceFact]:
    """Scan a single Swift source file and return native EvidenceFacts."""
    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    facts: List[EvidenceFact] = []
    lang = "swift"

    detected_framework: str | None = None
    if "vapor" in content.lower():
        detected_framework = "vapor"
    elif "kitura" in content.lower():
        detected_framework = "kitura"
    elif "alamofire" in content.lower():
        detected_framework = "alamofire"
    elif "swiftui" in content.lower():
        detected_framework = "swiftui"
    elif "uikit" in content.lower():
        detected_framework = "uikit"

    detected_library: str | None = None
    if "coredata" in content.lower():
        detected_library = "coredata"
    elif "realm" in content.lower():
        detected_library = "realm"
    elif "grdb" in content.lower():
        detected_library = "grdb"
    elif "firebase" in content.lower():
        detected_library = "firebase"
    elif "combine" in content.lower():
        detected_library = "combine"

    # 1. Imports
    for m in SWIFT_IMPORT_RE.finditer(content):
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
                library=mod.split(".")[0],
                extraction_confidence=1.0,
            )
        )

    # 2. Class / struct / enum / actor definitions
    for regex, kind in (
        (SWIFT_CLASS_RE, EvidenceKind.INHERITANCE),
        (SWIFT_STRUCT_RE, EvidenceKind.ARCHITECTURE_PATTERN),
        (SWIFT_ENUM_RE, EvidenceKind.ARCHITECTURE_PATTERN),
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

    # 3. Function definitions
    for m in SWIFT_FUNC_RE.finditer(content):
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
    for m in SWIFT_ENV_RE.finditer(content):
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

    # 5. Bridge presence and weakness pattern signals into facts
    legacy_sigs = _scan_swift_file(file_path)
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


def scan_swift_project_evidence(
    target_root: str | Path,
    exclude_dirs: Set[str] | None = None,
) -> List[FileEvidence]:
    """Scan a Swift project and return FileEvidence per file."""
    files = discover_swift_files(target_root, exclude_dirs=exclude_dirs)
    results: List[FileEvidence] = []
    for f in files:
        facts = _scan_swift_evidence(f)
        if facts:
            results.append(FileEvidence(file=str(f), facts=tuple(facts)))
    return results


def extract_swift_evidence(files: List[Path]) -> List[EvidenceFact]:
    """Extract concept-agnostic EvidenceFacts from a list of Swift files."""
    all_facts: List[EvidenceFact] = []
    for f in files:
        all_facts.extend(_scan_swift_evidence(f))
    return all_facts


def extract_swift_signals(files: List[Path]) -> List[Signal]:
    """Extract signals from a list of Swift files."""
    all_signals: List[Signal] = []
    for f in files:
        all_signals.extend(_scan_swift_file(f))
    return all_signals


# ─────────────────────────────────────────────────────────────────────────────
# Official SwiftScanner conforming to LanguageScanner protocol
# ─────────────────────────────────────────────────────────────────────────────


class SwiftScanner:
    """Authoritative Swift source code scanner for SDAT.

    Scans Swift codebases for system design patterns, presence/absence signals,
    and architectural smells across Vapor, Kitura, Alamofire, URLSession,
    Combine, SwiftUI, CoreData, Realm, and related Swift ecosystem libraries.
    Conforms to the LanguageScanner protocol.
    """

    language_id: str = "swift"
    file_extensions: tuple[str, ...] = (".swift",)

    def discover_files(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[Path]:
        """Walk root and return discovered Swift source files."""
        return discover_swift_files(root, exclude_dirs=exclude_dirs)

    # Phase 2.5 Common Evidence Model
    def scan_file_evidence(self, file_path: Path | str) -> List[EvidenceFact]:
        """Scan a single Swift file and return native EvidenceFacts."""
        return _scan_swift_evidence(Path(file_path))

    def extract_evidence(self, files: List[Path]) -> List[EvidenceFact]:
        """Extract concept-agnostic EvidenceFacts from a list of Swift files."""
        return extract_swift_evidence(files)

    def scan_project_evidence(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[FileEvidence]:
        """Scan an entire project directory and return FileEvidence per file."""
        return scan_swift_project_evidence(root, exclude_dirs=exclude_dirs)

    # Legacy Signal Protocol (backward compatibility)
    def scan_file(self, file_path: Path | str) -> List[Signal]:
        """Scan a single Swift file and return all detected signals."""
        return _scan_swift_file(Path(file_path))

    def extract_signals(self, files: List[Path]) -> List[Signal]:
        """Extract signals from a list of Swift files."""
        return extract_swift_signals(files)

    def scan_project(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[FileSignals]:
        """Scan an entire project directory and return FileSignals per file."""
        return scan_swift_project(root, exclude_dirs=exclude_dirs)
