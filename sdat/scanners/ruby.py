"""Ruby source file scanner for SDAT.

Reads Ruby (.rb) files and produces Signal objects and EvidenceFacts for
system-design concepts across Rails, Sinatra, Rack, Puma, Sidekiq, ActiveRecord,
Sequel, and related Ruby ecosystem patterns.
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
    "__pycache__",
    ".sdat-cache",
    ".idea",
    ".vscode",
    "bin",
    "obj",
    "tmp",
    "log",
    "coverage",
    ".bundle",
}

# ─────────────────────────────────────────────────────────────────────────────
# Pattern definitions — each (concept_id, signal_kind, regex, language_tag, EvidenceKind)
# ─────────────────────────────────────────────────────────────────────────────

# Foundation: Environment Configuration
CONFIG_PATTERNS: List[tuple] = [
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]dotenv['\"]|Dotenv\.load|dotenv-rails"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"ENV\s*\[['\"][A-Z0-9_]+['\"]\]|ENV\.fetch|ENV\["),
        "ruby",
        EvidenceKind.ENV_VAR,
    ),
    (
        "foundation.config",
        SignalKind.PRESENCE,
        re.compile(r"config\.|Rails\.application\.config|application\.rb"),
        "ruby",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Foundation: Logging
LOGGING_PATTERNS: List[tuple] = [
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"Rails\.logger|Logger\.new|logger\."),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]logger['\"]|include\s+Logger"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
    (
        "foundation.logging",
        SignalKind.PRESENCE,
        re.compile(r"Rails\.config\.log_level|lograge|logster"),
        "ruby",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Foundation: Caching
CACHING_PATTERNS: List[tuple] = [
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]redis['\"]|Redis\.new|redis-rb"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"Rails\.cache|cache\s+|cache_store|config\.cache_store"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.caching",
        SignalKind.PRESENCE,
        re.compile(r"dalli|memcached|memcache-client"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Foundation: Error Handling
ERROR_HANDLING_PATTERNS: List[tuple] = [
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"\bbegin\b.*\brescue\b|rescue\s+"),
        "ruby",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"\braise\b|\.raise\("),
        "ruby",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "foundation.error-handling",
        SignalKind.PRESENCE,
        re.compile(r"rescue_from|handle_exception"),
        "ruby",
        EvidenceKind.ANNOTATION,
    ),
]

# Foundation: Validation
VALIDATION_PATTERNS: List[tuple] = [
    (
        "foundation.validation",
        SignalKind.PRESENCE,
        re.compile(r"validates\s+presence_of|validates\s+uniqueness_of|validates_format_of"),
        "ruby",
        EvidenceKind.ANNOTATION,
    ),
    (
        "foundation.validation",
        SignalKind.PRESENCE,
        re.compile(r"include\s+ActiveModel::Validations|ActiveModel::Model"),
        "ruby",
        EvidenceKind.INHERITANCE,
    ),
]

# Foundation: Authentication
AUTH_PATTERNS: List[tuple] = [
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]devise['\"]|devise\s+|Devise\."),
        "ruby",
        EvidenceKind.IMPORT,
    ),
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]bcrypt['\"]|BCrypt::Password|bcrypt"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]jwt['\"]|JWT\.encode|JWT\.decode|jwt"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.auth",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]omniauth['\"]|OmniAuth"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
]

# Foundation: Authorization
AUTHORIZATION_PATTERNS: List[tuple] = [
    (
        "foundation.authorization",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]pundit['\"]|Pundit|authorize\s+|policy\s+"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
    (
        "foundation.authorization",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]cancancan['\"]|CanCanCan|ability\s+|cannot\?|can\?"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
]

# Foundation: Rate Limiting
RATE_LIMITING_PATTERNS: List[tuple] = [
    (
        "foundation.rate-limiting",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]rack-attack['\"]|Rack::Attack|rack-attack"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
    (
        "foundation.rate-limiting",
        SignalKind.PRESENCE,
        re.compile(r"throttle|rate_limit|rate_limiter"),
        "ruby",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Foundation: Client-Server & Web Frameworks
CLIENT_SERVER_PATTERNS: List[tuple] = [
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]rails['\"]|Rails::Application|class\s+\w+.*<\s*Rails"),
        "ruby",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]sinatra['\"]|Sinatra\.Base|register\s+Sinatra"),
        "ruby",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]rack['\"]|Rack::|Rack\.Builder|run\s+"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]puma['\"]|Puma\.server|puma"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.client-server",
        SignalKind.PRESENCE,
        re.compile(r"get\s+|post\s+|put\s+|delete\s+|patch\s+|\.route\("),
        "ruby",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Foundation: OpenAPI
OPENAPI_PATTERNS: List[tuple] = [
    (
        "foundation.openapi",
        SignalKind.PRESENCE,
        re.compile(r"swagger|openapi|rswag|apipie"),
        "ruby",
        EvidenceKind.FRAMEWORK_MARKER,
    ),
]

# Data: ORM & Database Access
DATA_ORM_PATTERNS: List[tuple] = [
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]active_record['\"]|ActiveRecord::Base|<\s*ApplicationRecord"),
        "ruby",
        EvidenceKind.INHERITANCE,
    ),
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]sequel['\"]|Sequel\.|Sequel::Model"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "data.orm",
        SignalKind.PRESENCE,
        re.compile(r"has_many|belongs_to|has_one|has_and_belongs_to_many"),
        "ruby",
        EvidenceKind.ANNOTATION,
    ),
]

# Data: Migrations
DATA_MIGRATIONS_PATTERNS: List[tuple] = [
    (
        "data.migrations",
        SignalKind.PRESENCE,
        re.compile(r"ActiveRecord::Migration|create_table|add_column|change_column|drop_table"),
        "ruby",
        EvidenceKind.MIGRATION,
    ),
    (
        "data.migrations",
        SignalKind.PRESENCE,
        re.compile(r"Sequel\.Migration|migration\s+|alter_table|create_table"),
        "ruby",
        EvidenceKind.MIGRATION,
    ),
]

# Data: Indexing
DATA_INDEXING_PATTERNS: List[tuple] = [
    (
        "data.indexing",
        SignalKind.PRESENCE,
        re.compile(r"add_index|index\s+|unique:\s*true"),
        "ruby",
        EvidenceKind.SCHEMA_DEF,
    ),
]

# Data: Backup
DATA_BACKUP_PATTERNS: List[tuple] = [
    (
        "data.backup",
        SignalKind.PRESENCE,
        re.compile(r"pg_dump|pg_basebackup|backup|dump_database"),
        "ruby",
        EvidenceKind.CALL,
    ),
]

# Security: CORS
SECURITY_CORS_PATTERNS: List[tuple] = [
    (
        "security.cors",
        SignalKind.PRESENCE,
        re.compile(r"rack-cors|Rack::Cors|Access-Control-Allow-Origin"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Security: Security Headers
SECURITY_HEADERS_PATTERNS: List[tuple] = [
    (
        "security.headers",
        SignalKind.PRESENCE,
        re.compile(
            r"secure_headers|content_security_policy|x_frame_options|strict_transport_security"
        ),
        "ruby",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Security: Dependency Scan
SECURITY_DEPENDENCY_SCAN_PATTERNS: List[tuple] = [
    (
        "security.dependency-scan",
        SignalKind.PRESENCE,
        re.compile(r"bundler-audit|bundler_audit|ruby-audit|brakeman"),
        "ruby",
        EvidenceKind.DEPENDENCY,
    ),
]

# Security: Secrets Management
SECURITY_SECRETS_MANAGEMENT_PATTERNS: List[tuple] = [
    (
        "security.secrets-management",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]aws-sdk-secretsmanager['\"]|SecretsManager|aws-secrets"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
    (
        "security.secrets-management",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]vault['\"]|Vault::|hashicorp"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
]

# Security: HTTPS
SECURITY_HTTPS_PATTERNS: List[tuple] = [
    (
        "security.https",
        SignalKind.PRESENCE,
        re.compile(r"force_ssl|config\.force_ssl|https://|TLS|OpenSSL"),
        "ruby",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Security: Input Sanitization
SECURITY_SANITIZATION_PATTERNS: List[tuple] = [
    (
        "security.sanitization",
        SignalKind.PRESENCE,
        re.compile(r"sanitize\s+|html_escape|h\(|ERB::Util|CGI\.escape"),
        "ruby",
        EvidenceKind.CALL,
    ),
]

# Observability: Metrics
OBS_METRICS_PATTERNS: List[tuple] = [
    (
        "observability.metrics",
        SignalKind.PRESENCE,
        re.compile(
            r"require\s+['\"]prometheus['\"]|prometheus-client|Prometheus::Client|counter|gauge"
        ),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "observability.metrics",
        SignalKind.PRESENCE,
        re.compile(r"statsd|dogstatsd|datadog"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Observability: Tracing
OBS_TRACING_PATTERNS: List[tuple] = [
    (
        "observability.tracing",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]opentelemetry['\"]|OpenTelemetry|opentelemetry-sdk"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
    (
        "observability.tracing",
        SignalKind.PRESENCE,
        re.compile(r"jaeger|zipkin|honeycomb"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Observability: Alerting
OBS_ALERTING_PATTERNS: List[tuple] = [
    (
        "observability.alerting",
        SignalKind.PRESENCE,
        re.compile(
            r"require\s+['\"]sentry-raven['\"]|require\s+['\"]sentry-ruby['\"]|Sentry\.|sentry-ruby|raven"
        ),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "observability.alerting",
        SignalKind.PRESENCE,
        re.compile(r"airbrake|rollbar|bugsnag"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Resilience: Circuit Breaker
RES_CIRCUIT_BREAKER_PATTERNS: List[tuple] = [
    (
        "foundation.circuit-breaker",
        SignalKind.PRESENCE,
        re.compile(
            r"require\s+['\"]circuitbox['\"]|circuitbox|CircuitBox|circuit_breaker|CircuitBreaker"
        ),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "foundation.circuit-breaker",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]oses-circuit-breaker['\"]|oses-circuit-breaker"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
]

# Resilience: Retries
RES_RETRIES_PATTERNS: List[tuple] = [
    (
        "foundation.retries",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]retries['\"]|retries\s+|with_retries|retry\b"),
        "ruby",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "foundation.retries",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]sidekiq-retries['\"]|sidekiq"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
]

# Resilience: Timeouts
RES_TIMEOUTS_PATTERNS: List[tuple] = [
    (
        "foundation.timeouts",
        SignalKind.PRESENCE,
        re.compile(r"Timeout\.|timeout\s*\(|Timeout\.timeout|Net::HTTP.*timeout"),
        "ruby",
        EvidenceKind.CONFIG_KEY,
    ),
]

# Resilience: Dead Letter Queue
RES_DEAD_LETTER_PATTERNS: List[tuple] = [
    (
        "resilience.dead-letter",
        SignalKind.PRESENCE,
        re.compile(r"dead.?letter|dlq|DeadLetter|sidekiq.*dead|resque.*failed"),
        "ruby",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Deployment: Health Checks
DEPLOY_HEALTHCHECKS_PATTERNS: List[tuple] = [
    (
        "deployment.healthchecks",
        SignalKind.PRESENCE,
        re.compile(r"/health|/healthz|/ping|healthcheck|health_check|status\?"),
        "ruby",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Performance: Connection Pooling
PERF_CONNECTION_POOL_PATTERNS: List[tuple] = [
    (
        "performance.connection-pool",
        SignalKind.PRESENCE,
        re.compile(r"connection_pool|ConnectionPool|pool_size|pool\b.*size"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "performance.connection-pool",
        SignalKind.PRESENCE,
        re.compile(r"hiredis|connection_pool\.new"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Performance: Async & Non-blocking I/O
PERF_ASYNC_PATTERNS: List[tuple] = [
    (
        "performance.async",
        SignalKind.PRESENCE,
        re.compile(
            r"require\s+['\"]concurrent['\"]|Concurrent::|future\s+|promise\s+|thread\s+|Thread\.new"
        ),
        "ruby",
        EvidenceKind.CONCURRENCY,
    ),
    (
        "performance.async",
        SignalKind.PRESENCE,
        re.compile(r"sidekiq|resque|delayed_job|active_job|perform_later|perform_async"),
        "ruby",
        EvidenceKind.ASYNC_PATTERN,
    ),
]

# Performance: Pagination
PERF_PAGINATION_PATTERNS: List[tuple] = [
    (
        "performance.pagination",
        SignalKind.PRESENCE,
        re.compile(r"paginate|page\s*\(|per_page|kaminari|will_paginate|offset\s+|limit\s+"),
        "ruby",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Streaming: Message Broker
STREAM_MSG_BROKER_PATTERNS: List[tuple] = [
    (
        "streaming.message-broker",
        SignalKind.PRESENCE,
        re.compile(
            r"require\s+['\"]bunny['\"]|Bunny\.|require\s+['\"]sneakers['\"]|sneakers|sidekiq|require\s+['\"]sidekiq['\"]"
        ),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "streaming.message-broker",
        SignalKind.PRESENCE,
        re.compile(r"kafka|require\s+['\"]ruby-kafka['\"]|kafka-rb"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Streaming: WebSockets
STREAM_WEBSOCKETS_PATTERNS: List[tuple] = [
    (
        "streaming.websockets",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]action_cable['\"]|ActionCable|ActionCable::Channel|websocket"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
    (
        "streaming.websockets",
        SignalKind.PRESENCE,
        re.compile(r"faye-websocket|websocket-driver|em-websocket"),
        "ruby",
        EvidenceKind.IMPORT,
    ),
]

# UX: Accessibility (a11y)
UX_ACCESSIBILITY_PATTERNS: List[tuple] = [
    (
        "ux.accessibility",
        SignalKind.PRESENCE,
        re.compile(r"aria-|role\s*=|alt\s*=|accessibility|a11y"),
        "ruby",
        EvidenceKind.ANNOTATION,
    ),
]

# Integration: GraphQL
INTEG_GRAPHQL_PATTERNS: List[tuple] = [
    (
        "integration.graphql",
        SignalKind.PRESENCE,
        re.compile(r"require\s+['\"]graphql['\"]|GraphQL::|graphql-rb|graphql_controller"),
        "ruby",
        EvidenceKind.INSTANTIATION,
    ),
]

# Integration: Webhooks
INTEG_WEBHOOKS_PATTERNS: List[tuple] = [
    (
        "integration.webhooks",
        SignalKind.PRESENCE,
        re.compile(r"webhook|webhook_callback|stripe_webhook|github_webhook"),
        "ruby",
        EvidenceKind.ARCHITECTURE_PATTERN,
    ),
]

# Misconfiguration patterns
EMPTY_RESCUE_RE = re.compile(r"\brescue\s+\b\s*(?:end|$)")
HARDCODED_SECRET_RE = re.compile(
    r"(?:api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
    re.IGNORECASE,
)

MISCONFIG_PATTERNS: List[tuple] = [
    (
        "foundation.error-handling",
        SignalKind.WEAKNESS,
        EMPTY_RESCUE_RE,
        "ruby",
        EvidenceKind.CONTROL_FLOW,
    ),
    (
        "security.cors",
        SignalKind.WEAKNESS,
        re.compile(r"origin\s*:\s*['\"]\*['\"]|Access-Control-Allow-Origin.*\*"),
        "ruby",
        EvidenceKind.CONFIG_KEY,
    ),
    (
        "security.secrets-management",
        SignalKind.WEAKNESS,
        HARDCODED_SECRET_RE,
        "ruby",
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


def _extract_ruby_scope(lines: list[str], line_idx: int) -> str | None:
    """Find enclosing class, module, or method definition for a given line."""
    cls_re = re.compile(r"^\s*class\s+([A-Za-z_]\w*)")
    mod_re = re.compile(r"^\s*module\s+([A-Za-z_]\w*)")
    def_re = re.compile(r"^\s*def\s+([A-Za-z_]\w*)")
    for idx in range(line_idx, -1, -1):
        line = lines[idx]
        m_cls = cls_re.match(line)
        if m_cls:
            return f"class {m_cls.group(1)}"
        m_mod = mod_re.match(line)
        if m_mod:
            return f"module {m_mod.group(1)}"
        m_def = def_re.match(line)
        if m_def:
            return m_def.group(1)
    return None


# ─────────────────────────────────────────────────────────────────────────────
# File discovery
# ─────────────────────────────────────────────────────────────────────────────

SUPPORTED_EXTENSIONS = {".rb"}


def discover_ruby_files(
    root: Path | str,
    exclude_dirs: Set[str] | None = None,
) -> List[Path]:
    """Find all Ruby files under root."""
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


def _scan_ruby_file(file_path: Path) -> List[Signal]:
    """Scan a single Ruby file and return all signals found."""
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
                        metadata={"language": "ruby"},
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
                        metadata={"language": "ruby", "type": "misconfiguration"},
                    )
                )

    return signals


def scan_ruby_project(
    target_root: str | Path,
    exclude_dirs: Set[str] | None = None,
) -> List[FileSignals]:
    """Scan a Ruby project and return FileSignals per file (legacy)."""
    files = discover_ruby_files(target_root, exclude_dirs=exclude_dirs)
    results: List[FileSignals] = []
    for f in files:
        sigs = _scan_ruby_file(f)
        if sigs:
            results.append(FileSignals(file=str(f), signals=sigs))
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Phase 2.5: Structural EvidenceFact extraction for Ruby
# ─────────────────────────────────────────────────────────────────────────────

RB_REQUIRE_RE = re.compile(r"require\s+['\"]([^'\"]+)['\"]")
RB_CLASS_RE = re.compile(r"class\s+([A-Za-z_]\w*)(?:\s*<\s*([A-Za-z_:]\w*))?")
RB_MODULE_RE = re.compile(r"module\s+([A-Za-z_]\w*)")
RB_DEF_RE = re.compile(r"def\s+([A-Za-z_]\w*[!?]?)")
RB_CONSTANT_RE = re.compile(r"([A-Z][A-Za-z0-9_]*(?:::[A-Za-z0-9_]+)*)")
RB_ENV_RE = re.compile(r"ENV\s*\[['\"]([A-Z0-9_]+)['\"]\]|ENV\.fetch\(['\"]([A-Z0-9_]+)['\"]")


def _scan_ruby_evidence(file_path: Path) -> List[EvidenceFact]:
    """Scan a single Ruby source file and return native EvidenceFacts."""
    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []

    facts: List[EvidenceFact] = []
    lang = "ruby"

    detected_framework: str | None = None
    if "rails" in content.lower() or "Rails" in content:
        detected_framework = "rails"
    elif "sinatra" in content.lower() or "Sinatra" in content:
        detected_framework = "sinatra"
    elif "rack" in content.lower() or "Rack" in content:
        detected_framework = "rack"

    detected_library: str | None = None
    if "sidekiq" in content.lower():
        detected_library = "sidekiq"
    elif "sequel" in content.lower():
        detected_library = "sequel"
    elif "active_record" in content.lower() or "activerecord" in content.lower():
        detected_library = "activerecord"
    elif "puma" in content.lower():
        detected_library = "puma"
    elif "devise" in content.lower():
        detected_library = "devise"

    # 1. Requires / imports
    for m in RB_REQUIRE_RE.finditer(content):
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
                library=mod.split("-")[0] if "-" in mod else mod,
                extraction_confidence=1.0,
            )
        )

    # 2. Class definitions / inheritance
    for m in RB_CLASS_RE.finditer(content):
        cls_name = m.group(1)
        parent = m.group(2)
        lr = _line_range(content, m.start(), m.end())
        kind = EvidenceKind.INHERITANCE if parent else EvidenceKind.ARCHITECTURE_PATTERN
        facts.append(
            EvidenceFact(
                kind=kind,
                subject=cls_name,
                language=lang,
                file_path=file_path,
                line_range=lr,
                snippet=m.group(0)[:200],
                parent_symbol=parent,
                framework=detected_framework,
                library=detected_library,
                extraction_confidence=1.0,
            )
        )

    # 3. Module definitions
    for m in RB_MODULE_RE.finditer(content):
        mod_name = m.group(1)
        lr = _line_range(content, m.start(), m.end())
        facts.append(
            EvidenceFact(
                kind=EvidenceKind.ARCHITECTURE_PATTERN,
                subject=mod_name,
                language=lang,
                file_path=file_path,
                line_range=lr,
                snippet=m.group(0)[:200],
                framework=detected_framework,
                extraction_confidence=1.0,
            )
        )

    # 4. Method definitions
    for m in RB_DEF_RE.finditer(content):
        method_name = m.group(1)
        lr = _line_range(content, m.start(), m.end())
        facts.append(
            EvidenceFact(
                kind=EvidenceKind.CALL,
                subject=method_name,
                language=lang,
                file_path=file_path,
                line_range=lr,
                snippet=m.group(0)[:200],
                extraction_confidence=1.0,
            )
        )

    # 5. Environment variables
    for m in RB_ENV_RE.finditer(content):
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

    # 6. Bridge presence and weakness pattern signals into facts
    legacy_sigs = _scan_ruby_file(file_path)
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


def _line_range(content: str, start_idx: int, end_idx: int) -> tuple[int, int]:
    """Convert character offsets to a 1-based inclusive line range."""
    l_start = content[:start_idx].count("\n") + 1
    l_end = content[:end_idx].count("\n") + 1
    return (l_start, l_end)


# ─────────────────────────────────────────────────────────────────────────────
# Project-level EvidenceFact scanning
# ─────────────────────────────────────────────────────────────────────────────


def scan_ruby_project_evidence(
    target_root: str | Path,
    exclude_dirs: Set[str] | None = None,
) -> List[FileEvidence]:
    """Scan a Ruby project and return FileEvidence per file."""
    files = discover_ruby_files(target_root, exclude_dirs=exclude_dirs)
    results: List[FileEvidence] = []
    for f in files:
        facts = _scan_ruby_evidence(f)
        if facts:
            results.append(FileEvidence(file=str(f), facts=tuple(facts)))
    return results


def extract_ruby_evidence(files: List[Path]) -> List[EvidenceFact]:
    """Extract concept-agnostic EvidenceFacts from a list of Ruby files."""
    all_facts: List[EvidenceFact] = []
    for f in files:
        all_facts.extend(_scan_ruby_evidence(f))
    return all_facts


def extract_ruby_signals(files: List[Path]) -> List[Signal]:
    """Extract signals from a list of Ruby files."""
    all_signals: List[Signal] = []
    for f in files:
        all_signals.extend(_scan_ruby_file(f))
    return all_signals


# ─────────────────────────────────────────────────────────────────────────────
# Official RubyScanner conforming to LanguageScanner protocol
# ─────────────────────────────────────────────────────────────────────────────


class RubyScanner:
    """Authoritative Ruby source code scanner for SDAT.

    Scans Ruby codebases for system design patterns, presence/absence signals,
    and architectural smells across Rails, Sinatra, Rack, Puma, Sidekiq,
    ActiveRecord, Sequel, and related Ruby ecosystem libraries.
    Conforms to the LanguageScanner protocol.
    """

    language_id: str = "ruby"
    file_extensions: tuple[str, ...] = (".rb",)

    def discover_files(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[Path]:
        """Walk root and return discovered Ruby source files."""
        return discover_ruby_files(root, exclude_dirs=exclude_dirs)

    # Phase 2.5 Common Evidence Model
    def scan_file_evidence(self, file_path: Path | str) -> List[EvidenceFact]:
        """Scan a single Ruby file and return native EvidenceFacts."""
        return _scan_ruby_evidence(Path(file_path))

    def extract_evidence(self, files: List[Path]) -> List[EvidenceFact]:
        """Extract concept-agnostic EvidenceFacts from a list of Ruby files."""
        return extract_ruby_evidence(files)

    def scan_project_evidence(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[FileEvidence]:
        """Scan an entire project directory and return FileEvidence per file."""
        return scan_ruby_project_evidence(root, exclude_dirs=exclude_dirs)

    # Legacy Signal Protocol (backward compatibility)
    def scan_file(self, file_path: Path | str) -> List[Signal]:
        """Scan a single Ruby file and return all detected signals."""
        return _scan_ruby_file(Path(file_path))

    def extract_signals(self, files: List[Path]) -> List[Signal]:
        """Extract signals from a list of Ruby files."""
        return extract_ruby_signals(files)

    def scan_project(
        self,
        root: Path | str,
        exclude_dirs: Set[str] | None = None,
    ) -> List[FileSignals]:
        """Scan an entire project directory and return FileSignals per file."""
        return scan_ruby_project(root, exclude_dirs=exclude_dirs)
