"""Lab 8 H1: Prove or replace an AI-generated module (`logging_setup.py`).

Tests all five required edge-case categories:
1. Empty input
2. Zero
3. Very large values
4. Vietnamese text
5. Wrong types
"""

from __future__ import annotations

import json
import logging

import pytest

from assistant_core.logging_setup import JsonFormatter, setup_logging


@pytest.fixture(autouse=True)
def _restore_root_logger():
    root = logging.getLogger()
    old_handlers = root.handlers[:]
    old_level = root.level
    try:
        yield
    finally:
        root.handlers[:] = old_handlers
        root.setLevel(old_level)


def _make_record(msg: str = "handled", **extra: object) -> logging.LogRecord:
    record = logging.LogRecord(
        name="assistant_core",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg=msg,
        args=(),
        exc_info=None,
    )
    for key, value in extra.items():
        setattr(record, key, value)
    return record


def test_json_formatter_empty_message():
    payload = json.loads(JsonFormatter().format(_make_record("")))
    assert payload == {"level": "INFO", "logger": "assistant_core", "msg": ""}


def test_setup_logging_empty_string_falls_back_to_info():
    setup_logging("")
    assert logging.getLogger().level == logging.INFO


def test_json_formatter_preserves_zero_latency():
    payload = json.loads(JsonFormatter().format(_make_record("ok", latency_ms=0)))
    assert payload["latency_ms"] == 0


def test_setup_logging_zero_falls_back_to_info():
    setup_logging(0)  # type: ignore[arg-type]
    assert logging.getLogger().level == logging.INFO


def test_json_formatter_very_large_values():
    huge_msg = "A" * 20_000
    payload = json.loads(JsonFormatter().format(_make_record(huge_msg, latency_ms=10**18)))
    assert len(payload["msg"]) == 20_000
    assert payload["latency_ms"] == 10**18


def test_setup_logging_very_large_int_falls_back_to_info():
    setup_logging(10**9)  # type: ignore[arg-type]
    assert logging.getLogger().level == logging.INFO


def test_json_formatter_vietnamese_utf8_preserved():
    raw = JsonFormatter().format(
        _make_record("Đăng ký khóa luận với 118 tín chỉ", intent="học vụ"),
    )
    assert "Đăng ký khóa luận với 118 tín chỉ" in raw
    payload = json.loads(raw)
    assert payload["intent"] == "học vụ"


def test_setup_logging_vietnamese_invalid_level_falls_back_to_info():
    setup_logging("cảnh báo")
    assert logging.getLogger().level == logging.INFO


def test_json_formatter_non_serializable_extra_does_not_crash():
    raw = JsonFormatter().format(_make_record("bad extra", intent=object()))
    payload = json.loads(raw)
    assert isinstance(payload["intent"], str)


@pytest.mark.parametrize("bad_level", [None, ["DEBUG"], {"level": "INFO"}])
def test_setup_logging_wrong_types_fall_back_to_info(bad_level: object):
    setup_logging(bad_level)  # type: ignore[arg-type]
    assert logging.getLogger().level == logging.INFO


def test_setup_logging_valid_case_insensitive_level():
    setup_logging("  debug ")
    assert logging.getLogger().level == logging.DEBUG
    setup_logging("INFO")
