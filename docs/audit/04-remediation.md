# 04 — Architectural Remediation Guide

> **तन्त्रविन्यास-निरीक्षा (निरीक्षा)** — System Design Audit Tool
> *Target:* `sdat` | *Path:* `D:\claude-tmp\sdat`
> **AI Reasoning Engine:** Deterministic Mode (AI Disabled)

---

## Executive Architectural Summary

Deterministic audit completed for sdat. Found 40 implemented architectural patterns and 5 high-priority risks requiring remediation. (AI reasoning was disabled via --no-ai).

---

## Prioritized Architectural Action Plans

### 1. [HIGH] Cors Policy

**Concept ID:** `security.cors` | **Status:** `misconfigured` | **Confidence:** `0.80`

#### Finding
Cors Policy is currently misconfigured.

#### Evidence
- Location: `D:\claude-tmp\sdat\ai\enrichment.py:89`
  ```text
  CORS
  ```
- Location: `D:\claude-tmp\sdat\concepts\__init__.py:217`
  ```text
  CORS
  ```
- Location: `D:\claude-tmp\sdat\concepts\__init__.py:224`
  ```text
  Access-Control-Allow-Origin
  ```
- Location: `D:\claude-tmp\sdat\knowledge\registry.py:1513`
  ```text
  CORS
  ```
- Location: `D:\claude-tmp\sdat\rules\architecture.py:135`
  ```text
  CORS
  ```
- Location: `D:\claude-tmp\sdat\scanners\dart.py:253`
  ```text
  [WEAKNESS] Access-Control-Allow-Origin.*\*
  ```
- Location: `D:\claude-tmp\sdat\scanners\python.py:145`
  ```text
  [WEAKNESS] Access-Control-Allow-Origin.*\*
  ```
- Location: `D:\claude-tmp\sdat\scanners\ruby.py:267`
  ```text
  [WEAKNESS] Access-Control-Allow-Origin.*\*
  ```

#### Why It Matters
Permissive wildcard CORS headers allow unauthorized cross-origin web applications to interact with authenticated API endpoints using user session credentials.

#### Architectural Impact
Potential cross-site request forgery and token exfiltration by malicious browser origins.

#### Architectural Reasoning (none)
> Deterministic rule engine identified security.cors as MISCONFIGURED. 

#### Recommended Solution
Configure CORS with an explicit allowlist of origins. Avoid Access-Control-Allow-Origin: *.

#### Concrete Implementation Steps
- 1. Review system requirements for Cors Policy
- 2. Adopt canonical libraries and configuration
- 3. Add integration test covering Cors Policy behavior

#### Validation Criteria
Run automated tests verifying Cors Policy operates under stress conditions.

---

### 2. [HIGH] Centralised Error Handling

**Concept ID:** `foundation.error-handling` | **Status:** `misconfigured` | **Confidence:** `0.80`

#### Finding
Centralised Error Handling is currently misconfigured.

#### Evidence
- Location: `D:\claude-tmp\sdat\ai\adapters\gemma.py:45`
  ```text
  try:
  ```
- Location: `D:\claude-tmp\sdat\ai\adapters\openrouter.py:115`
  ```text
  try:
  ```
- Location: `D:\claude-tmp\sdat\ai\config.py:175`
  ```text
  try:
  ```
- Location: `D:\claude-tmp\sdat\ai\enrichment.py:274`
  ```text
  try:
  ```
- Location: `D:\claude-tmp\sdat\ai\enrichment.py:144`
  ```text
  middleware
  ```
- Location: `D:\claude-tmp\sdat\cli.py:142`
  ```text
  [WEAKNESS] print(f"  ⚠ Agent [{event.agent_id}]: retry {event.attempt}/{event.max_retries} ({event.error
  ```
- Location: `D:\claude-tmp\sdat\cli.py:149`
  ```text
  [WEAKNESS] print(f"  ✗ Agent [{event.agent_id}]: execution failed ({event.error
  ```
- Location: `D:\claude-tmp\sdat\cli.py:716`
  ```text
  [WEAKNESS] print(f"\nERROR: Audit execution error
  ```

#### Why It Matters
Bare except handlers catch system exit signals and silently suppress critical debugging context, leaving the application in an indeterminate state.

#### Architectural Impact
Silent failures during unexpected edge cases, corrupting transactional state.

#### Architectural Reasoning (none)
> Deterministic rule engine identified foundation.error-handling as MISCONFIGURED. 

#### Recommended Solution
Add a central error handler. Avoid bare except: and print(e); use proper error handlers.

#### Concrete Implementation Steps
- 1. Review system requirements for Centralised Error Handling
- 2. Adopt canonical libraries and configuration
- 3. Add integration test covering Centralised Error Handling behavior

#### Validation Criteria
Run automated tests verifying Centralised Error Handling operates under stress conditions.

---

### 3. [HIGH] Orm / Query Builder

**Concept ID:** `data.orm` | **Status:** `misconfigured` | **Confidence:** `0.80`

#### Finding
Orm / Query Builder is currently misconfigured.

#### Evidence
- Location: `D:\claude-tmp\sdat\backend\analyzer.py:62`
  ```text
  SQLAlchemy
  ```
- Location: `D:\claude-tmp\sdat\backend\analyzer.py:67`
  ```text
  TypeORM
  ```
- Location: `D:\claude-tmp\sdat\backend\knowledge_pack.py:193`
  ```text
  SQLAlchemy
  ```
- Location: `D:\claude-tmp\sdat\scanners\php.py:3`
  ```text
  Eloquent
  ```
- Location: `D:\claude-tmp\sdat\scanners\python.py:110`
  ```text
  SQLAlchemy
  ```
- Location: `D:\claude-tmp\sdat\swarm\agents\database.py:62`
  ```text
  [WEAKNESS] execute(" in snip or "raw(" in snip or "cursor.execute" in snip:
                if "%s" in snip or "format(" in snip or "f\"" in snip or "+
  ```

#### Why It Matters
Does the project use an ORM or query builder instead of raw SQL?

#### Architectural Impact
Unmitigated risks in Orm / Query Builder may cause system instability or downtime.

#### Architectural Reasoning (none)
> Deterministic rule engine identified data.orm as MISCONFIGURED. 

#### Recommended Solution
Use an ORM (SQLAlchemy, Prisma, TypeORM, Sequelize) to avoid SQL injection and gain schema tooling.

#### Concrete Implementation Steps
- 1. Review system requirements for Orm / Query Builder
- 2. Adopt canonical libraries and configuration
- 3. Add integration test covering Orm / Query Builder behavior

#### Validation Criteria
Run automated tests verifying Orm / Query Builder operates under stress conditions.

---

### 4. [HIGH] Algo Complexity

**Concept ID:** `core.algo-complexity` | **Status:** `misconfigured` | **Confidence:** `0.88`

#### Finding
Algo Complexity is currently misconfigured.

#### Evidence
- Location: `D:\claude-tmp\sdat\discovery.py:84`
  ```text
  nested loop detected: range(max_depth) -> inner loop
  ```
- Location: `D:\claude-tmp\sdat\kb.py:44`
  ```text
  nested loop detected: os.walk(CONCEPTS_DIR) -> inner loop
  ```
- Location: `D:\claude-tmp\sdat\backend\analyzer.py:118`
  ```text
  nested loop detected: facts -> inner loop
  ```

#### Why It Matters
Are algorithmic complexity bounds (avoiding nested unbounded loops and quadratic scaling) enforced?

#### Architectural Impact
Unmitigated risks in Algo Complexity may cause system instability or downtime.

#### Architectural Reasoning (none)
> Deterministic rule engine identified core.algo-complexity as MISCONFIGURED. 

#### Recommended Solution
Replace nested O(n^2) loops with hash-map lookups (O(1)), indexed lookups, or enforce pagination/batching boundaries.

#### Concrete Implementation Steps
- 1. Review system requirements for Algo Complexity
- 2. Adopt canonical libraries and configuration
- 3. Add integration test covering Algo Complexity behavior

#### Validation Criteria
Run automated tests verifying Algo Complexity operates under stress conditions.

---

### 5. [HIGH] Serving Infrastructure

**Concept ID:** `ml.serving-infrastructure` | **Status:** `misconfigured` | **Confidence:** `0.85`

#### Finding
Serving Infrastructure is currently misconfigured.

#### Evidence
- Location: `D:\claude-tmp\sdat\ai\gateway.py:221`
  ```text
  class OpenAICompatibleProvider(AIProvider): """OpenAI-compatible REST provider (OpenAI, Groq, Mistral, Local vLLM, etc.)."""
  ```
- Location: `D:\claude-tmp\sdat\cli.py:690`
  ```text
  try: result = run_audit_pipeline( target_root=target_path,
  ```
- Location: `D:\claude-tmp\sdat\concepts\__init__.py:583`
  ```text
  ML_MODEL_SERVING = Concept( id="ml.model-serving", name="ML Model Serving", category=Category.ML_AI, priority=Priority.LOW, question="Does the project serve ML models (TorchServe,
  ```

#### Why It Matters
Are machine learning inference timeouts, request batching bounds, and GPU worker pools isolated from web traffic?

#### Architectural Impact
Unmitigated risks in Serving Infrastructure may cause system instability or downtime.

#### Architectural Reasoning (none)
> Deterministic rule engine identified ml.serving-infrastructure as MISCONFIGURED. 

#### Recommended Solution
Enforce max_batch_size caps and request timeout deadlines on model inference routes to protect GPU compute from unbounded queue saturation.

#### Concrete Implementation Steps
- 1. Review system requirements for Serving Infrastructure
- 2. Adopt canonical libraries and configuration
- 3. Add integration test covering Serving Infrastructure behavior

#### Validation Criteria
Run automated tests verifying Serving Infrastructure operates under stress conditions.

---


### Note on Verification
SDAT remediation guidance is generated to assist architectural evolution. All recommended steps 
should be tested in staging environments before production deployment.

*Developed by shubh06 — तन्त्रविन्यास-निरीक्षा*