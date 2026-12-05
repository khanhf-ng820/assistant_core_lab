# Lab 8 — Part C.2 & C.3: Logging-Led Debugging & Bug-Report Coordination

**Owner:** Nguyễn Phúc Khánh (25125086) — Team Integration Lead  
**Reviewer:** Lý Tuấn Kiệt (25125022)  
**Date:** 2026-12-04

---

## Part C.2 — Logging-Led Debugging

### 1. Normal execution (`degraded: false`)

Command run from `lab08/starter/`:

```bash
.venv/bin/python -m assistant_core "I lost my student card"
```

Observed `stderr` (JSON log) and `stdout`:

```json
{"level": "INFO", "logger": "assistant_core", "msg": "handled", "intent": "rule", "latency_ms": 4.9, "session": "local", "degraded": false}
```

```text
According to 3 Student card replacement: A lost student card can be replaced at Student Affairs (room I.102).
  source: S26#3 — 3 Student card replacement
```

### 2. Degraded-mode execution (`WARNING` + `degraded: true`)

Simulating an unreachable LLM provider (`ollama` on closed local port) from `lab08/starter/`:

```bash
LLM_PROVIDER=ollama LLM_BASE_URL=http://127.0.0.1:9 .venv/bin/python -m assistant_core "I lost my student card"
```

Observed `stderr` (JSON logs) and `stdout`:

```json
{"level": "INFO", "logger": "httpx", "msg": "HTTP Request: POST http://127.0.0.1:9/api/chat \"HTTP/1.1 400 Bad Request\""}
{"level": "WARNING", "logger": "assistant_core.rag", "msg": "llm attempt 1 failed: ollama failed: HTTPStatusError"}
{"level": "INFO", "logger": "httpx", "msg": "HTTP Request: POST http://127.0.0.1:9/api/chat \"HTTP/1.1 400 Bad Request\""}
{"level": "WARNING", "logger": "assistant_core.rag", "msg": "llm attempt 2 failed: ollama failed: HTTPStatusError"}
{"level": "INFO", "logger": "assistant_core", "msg": "handled", "intent": "rule", "latency_ms": 18.5, "session": "local", "degraded": true}
```

```text
3 Student card replacement: A lost student card can be replaced at Student Affairs (room I.102). The replacement fee is 50,000 VND and the new card is ready in 3 working days.
  source: S26#3 — 3 Student card replacement
```

### Log Hygiene Verification

- Structured JSON lines include `level`, `logger`, `msg`, `intent`, `latency_ms`, `session`, and `degraded`.
- `WARNING` lines pinpoint the failing dependency (`assistant_core.rag`, retry attempts 1 and 2) while the service falls back gracefully to deterministic source-backed retrieval (`degraded: true`).
- No API keys, secrets, or student PII appear in any log line.

---

## Part C.3 — Bug Reports (using `lab08/worksheets/bug_report_template.md`)

### BUG-7: Fee question with the number written as a word gives a wrong total

**Found by:** Nguyễn Phúc Khánh (Team Integration Lead)   **Date:** 2026-12-04   **Severity:** major  
**Where:** backend (`lab08/starter/src/assistant_core/tools.py`)

#### Steps to reproduce
1. `cd lab08/starter`
2. Run `.venv/bin/python -m assistant_core "tuition for 18 credits and two retakes"`

#### Expected
`9,450,000 VND` (18 × 450,000 + 2 × 1.5 × 450,000 = 8,100,000 + 1,350,000 = 9,450,000 VND).

#### Actual
```text
{"level": "INFO", "logger": "assistant_core", "msg": "handled", "intent": "fee", "latency_ms": 0.7, "session": "local", "degraded": false}
Your tuition is 8,100,000 VND.
```

#### Evidence
CLI output above: retake credits (`"two retakes"`) were silently ignored, returning `8,100,000 VND`.

#### Cause
`parse_credits` in `tools.py` only extracts digit sequences (`\d+`), so English number words such as `"two"` are not matched.

#### Fix & Regression Test
Tracked for team decision (support `"one"`…`"ten"` or prompt the user to enter digits) and Part E regression test (`test_retake_number_as_word`).

---

### BUG-8: `test_settings_repr_hides_secrets` fails on `/Users/admin/...` workspaces

**Found by:** Nguyễn Phúc Khánh (Team Integration Lead)   **Date:** 2026-12-04   **Severity:** minor  
**Where:** tests (`lab08/starter/tests/test_security.py`)

#### Steps to reproduce
1. Check out the repository under a path containing `admin` (e.g., `/Users/admin/...`).
2. `cd lab08/starter && .venv/bin/python -m pytest -q tests/test_security.py`

#### Expected
`test_settings_repr_hides_secrets` passes because `llm_api_key` and `api_admin_key` use `Field(repr=False)`.

#### Actual
```text
FAILED tests/test_security.py::test_settings_repr_hides_secrets - assert ('sk...
E       assert ('sk-abc' not in "Settings(da...sistant.db')"
E         'adm' is contained here:
E           Settings(data_dir=PosixPath('/Users/admin/.../lab08/starter/data'), ...)
E         ?                                     +++)
```

#### Evidence
`pytest -q` baseline run in `lab08/starter`: `60 passed, 3 failed` (2 expected G1 injection tests + `test_settings_repr_hides_secrets`).

#### Cause
The test uses `"adm"` as the dummy `api_admin_key` value and asserts `"adm" not in repr(s)`, which matches the unrelated `data_dir` path `/Users/admin/...` on macOS/Linux hosts with username `admin`.

#### Fix & Regression Test
To be coordinated with Part D owner (Trần Phúc Khánh): use a distinct dummy secret such as `"adm-secret-test-999"` in `test_security.py` so `repr(s)` does not false-positive on the workspace path.
