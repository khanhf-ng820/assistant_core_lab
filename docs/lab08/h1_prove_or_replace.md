# Lab 8 — H1: Prove It, or Replace It

Owner: Đặng Xuân Phát (25125062)
Target module: `lab08/starter/src/assistant_core/logging_setup.py` (`JsonFormatter.format`, `setup_logging`) — originally authored with AI assistance in Lab 3 (recorded in [`docs/ai-use-log.md`](../ai-use-log.md)).
Test suite: `lab08/starter/tests/test_h1_logging.py`

## Edge-case coverage (5 required categories)

1. **Empty input:** Empty log message (`""`) and `setup_logging("")`.
2. **Zero:** `latency_ms=0` in structured log extras and `setup_logging(0)`.
3. **Very large values:** `20_000`-character message, `latency_ms=10**18`, and `setup_logging(10**9)`.
4. **Vietnamese text:** UTF-8 Vietnamese message/intent (`"Đăng ký khóa luận với 118 tín chỉ"`, `intent="học vụ"`) and invalid Vietnamese level string (`"cảnh báo"`).
5. **Wrong types:** Non-JSON-serializable extra (`intent=object()`) and invalid `level` types (`None`, `["DEBUG"]`, `{"level": "INFO"}`).

## Before vs. after fix

- **Before fix (`pytest -q tests/test_h1_logging.py`):** **9 failed, 4 passed**.
  - `setup_logging("")`, `setup_logging("cảnh báo")`, and `setup_logging("  debug ")` raised `ValueError: Unknown level`.
  - `setup_logging(0)` silently set `NOTSET` (`0`) and `setup_logging(10**9)` set level `1000000000` (suppressing all logs).
  - `setup_logging(None)` / list / dict raised `TypeError: Level not an integer or a valid string`.
  - `JsonFormatter().format(...)` with `intent=object()` raised `TypeError: Object of type object is not JSON serializable`.
- **Fix applied in `lab08/starter/src/assistant_core/logging_setup.py`:**
  - Added `_resolve_level()` to normalize valid named/standard integer levels safely and fall back to `logging.INFO` for empty strings, zero, out-of-range integers, unknown/Vietnamese strings, and wrong types (including `bool`).
  - Added `default=str` to `json.dumps(data, ensure_ascii=False, default=str)` in `JsonFormatter.format()` so unexpected extra object types serialize instead of crashing logging.
- **After fix (`pytest -q tests/test_h1_logging.py`):** **13 passed**.
