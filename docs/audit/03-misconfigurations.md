# System Design Audit — Misconfigurations

**Generated:** 2026-12-11T05:54:28+00:00
**Target:** D:\claude-tmp\sdat
**SDAT version:** 1.2

> This report lists system-design concepts that **exist but are fragile, incorrect, or misconfigured**.
> These are the findings most likely to cause crashes or security vulnerabilities.

---

## Core

### algo-complexity
- **Status:** misconfigured
- **Priority:** high
- **Confidence:** 0.88/1.0
- **Misconfiguration:** Found 12 nested iterative loop structure(s) prone to O(n^2) quadratic latency amplification.
- **Evidence:**
  - `D:\claude-tmp\sdat\discovery.py:84`
    ```text
    nested loop detected: range(max_depth) -> inner loop
    ```
  - `D:\claude-tmp\sdat\kb.py:44`
    ```text
    nested loop detected: os.walk(CONCEPTS_DIR) -> inner loop
    ```
  - `D:\claude-tmp\sdat\backend\analyzer.py:118`
    ```text
    nested loop detected: facts -> inner loop
    ```
- **Fix:** Replace nested O(n^2) loops with hash-map lookups (O(1)), indexed lookups, or enforce pagination/batching boundaries.

## Data

### ORM / Query Builder
- **Status:** misconfigured
- **Priority:** high
- **Confidence:** 0.80/1.0
- **Misconfiguration:** [WEAKNESS] execute(" in snip or "raw(" in snip or "cursor.execute" in snip:
                if "%s" in snip or "format(" in snip or "f\"" in snip or "+
- **Evidence:**
  - `D:\claude-tmp\sdat\backend\analyzer.py:62`
    ```text
    SQLAlchemy
    ```
  - `D:\claude-tmp\sdat\backend\analyzer.py:67`
    ```text
    TypeORM
    ```
  - `D:\claude-tmp\sdat\backend\knowledge_pack.py:193`
    ```text
    SQLAlchemy
    ```
  - `D:\claude-tmp\sdat\scanners\php.py:3`
    ```text
    Eloquent
    ```
  - `D:\claude-tmp\sdat\scanners\python.py:110`
    ```text
    SQLAlchemy
    ```
  - `D:\claude-tmp\sdat\swarm\agents\database.py:62`
    ```text
    [WEAKNESS] execute(" in snip or "raw(" in snip or "cursor.execute" in snip:
                if "%s" in snip or "format(" in snip or "f\"" in snip or "+
    ```
- **Fix:** Use an ORM (SQLAlchemy, Prisma, TypeORM, Sequelize) to avoid SQL injection and gain schema tooling.

## Foundation

### Centralised Error Handling
- **Status:** misconfigured
- **Priority:** high
- **Confidence:** 0.80/1.0
- **Misconfiguration:** [WEAKNESS] print(f"  ⚠ Agent [{event.agent_id}]: retry {event.attempt}/{event.max_retries} ({event.error; [WEAKNESS] print(f"  ✗ Agent [{event.agent_id}]: execution failed ({event.error; [WEAKNESS] print(f"\nERROR: Audit execution error
- **Evidence:**
  - `D:\claude-tmp\sdat\ai\adapters\gemma.py:45`
    ```text
    try:
    ```
  - `D:\claude-tmp\sdat\ai\adapters\openrouter.py:115`
    ```text
    try:
    ```
  - `D:\claude-tmp\sdat\ai\config.py:175`
    ```text
    try:
    ```
  - `D:\claude-tmp\sdat\ai\enrichment.py:274`
    ```text
    try:
    ```
  - `D:\claude-tmp\sdat\ai\enrichment.py:144`
    ```text
    middleware
    ```
  - `D:\claude-tmp\sdat\cli.py:142`
    ```text
    [WEAKNESS] print(f"  ⚠ Agent [{event.agent_id}]: retry {event.attempt}/{event.max_retries} ({event.error
    ```
  - `D:\claude-tmp\sdat\cli.py:149`
    ```text
    [WEAKNESS] print(f"  ✗ Agent [{event.agent_id}]: execution failed ({event.error
    ```
  - `D:\claude-tmp\sdat\cli.py:716`
    ```text
    [WEAKNESS] print(f"\nERROR: Audit execution error
    ```
- **Fix:** Add a central error handler. Avoid bare except: and print(e); use proper error handlers.

## Ml

### serving-infrastructure
- **Status:** misconfigured
- **Priority:** high
- **Confidence:** 0.85/1.0
- **Misconfiguration:** Model serving endpoint lacks request batch size limits and inference timeout deadlines.
- **Evidence:**
  - `D:\claude-tmp\sdat\ai\gateway.py:221`
    ```text
    class OpenAICompatibleProvider(AIProvider): """OpenAI-compatible REST provider (OpenAI, Groq, Mistral, Local vLLM, etc.)."""
    ```
  - `D:\claude-tmp\sdat\cli.py:690`
    ```text
    try: result = run_audit_pipeline( target_root=target_path,
    ```
  - `D:\claude-tmp\sdat\concepts\__init__.py:583`
    ```text
    ML_MODEL_SERVING = Concept( id="ml.model-serving", name="ML Model Serving", category=Category.ML_AI, priority=Priority.LOW, question="Does the project serve ML models (TorchServe, 
    ```
- **Fix:** Enforce max_batch_size caps and request timeout deadlines on model inference routes to protect GPU compute from unbounded queue saturation.

## Networking

### transport-protocols
- **Status:** misconfigured
- **Priority:** high
- **Confidence:** 0.88/1.0
- **Misconfiguration:** Network/HTTP client calls observed without explicit timeout bounds (default infinite blocking).
- **Evidence:**
  - `D:\claude-tmp\sdat\backend\analyzer.py:326`
    ```text
    has_ext = bool(re.search(r"""\b(?:requests\.|http\.Client|axios\.|fetch\(|HttpClient)\b""", code_text))
    ```
  - `D:\claude-tmp\sdat\backend\analyzer.py:326`
    ```text
    has_ext = bool(re.search(r"""\b(?:requests\.|http\.Client|axios\.|fetch\(|HttpClient)\b""", code_text))
    ```
  - `D:\claude-tmp\sdat\backend\knowledge_pack.py:436`
    ```text
    ext_calls = [f for f in facts if f.kind == EvidenceKind.CALL and any(c in f.subject.lower() for c in ("requests", "http.get", "http.post", "axios", "fetch"))]
    ```
- **Fix:** Configure explicit connect and read timeouts (e.g. timeout=5.0 or httpx.Timeout(5.0)) on all HTTP/network clients to avert thread pool exhaustion.

## Security

### CORS Policy
- **Status:** misconfigured
- **Priority:** high
- **Confidence:** 0.80/1.0
- **Misconfiguration:** [WEAKNESS] Access-Control-Allow-Origin.*\*; [WEAKNESS] Access-Control-Allow-Origin.*\*; [WEAKNESS] Access-Control-Allow-Origin.*\*
- **Evidence:**
  - `D:\claude-tmp\sdat\ai\enrichment.py:89`
    ```text
    CORS
    ```
  - `D:\claude-tmp\sdat\concepts\__init__.py:217`
    ```text
    CORS
    ```
  - `D:\claude-tmp\sdat\concepts\__init__.py:224`
    ```text
    Access-Control-Allow-Origin
    ```
  - `D:\claude-tmp\sdat\knowledge\registry.py:1513`
    ```text
    CORS
    ```
  - `D:\claude-tmp\sdat\rules\architecture.py:135`
    ```text
    CORS
    ```
  - `D:\claude-tmp\sdat\scanners\dart.py:253`
    ```text
    [WEAKNESS] Access-Control-Allow-Origin.*\*
    ```
  - `D:\claude-tmp\sdat\scanners\python.py:145`
    ```text
    [WEAKNESS] Access-Control-Allow-Origin.*\*
    ```
  - `D:\claude-tmp\sdat\scanners\ruby.py:267`
    ```text
    [WEAKNESS] Access-Control-Allow-Origin.*\*
    ```
- **Fix:** Configure CORS with an explicit allowlist of origins. Avoid Access-Control-Allow-Origin: *.


---
*Generated by SDAT — System Design Audit Tool*
