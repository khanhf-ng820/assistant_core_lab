"""Structured (JSON) logging. Never log secrets or full user messages."""

from __future__ import annotations

import json
import logging

_NAMED_LEVELS = {
    "CRITICAL": logging.CRITICAL,
    "ERROR": logging.ERROR,
    "WARNING": logging.WARNING,
    "WARN": logging.WARNING,
    "INFO": logging.INFO,
    "DEBUG": logging.DEBUG,
}
_VALID_INT_LEVELS = frozenset(_NAMED_LEVELS.values())


def _resolve_level(level: object) -> int:
    """Resolve a logging level string or standard int, defaulting safely to INFO."""
    if isinstance(level, bool):
        return logging.INFO
    if isinstance(level, int):
        return level if level in _VALID_INT_LEVELS else logging.INFO
    if isinstance(level, str):
        return _NAMED_LEVELS.get(level.strip().upper(), logging.INFO)
    return logging.INFO


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        data: dict[str, object] = {
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
        }
        for key in ("intent", "latency_ms", "session", "degraded"):
            if hasattr(record, key):
                data[key] = getattr(record, key)
        return json.dumps(data, ensure_ascii=False, default=str)


def setup_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(_resolve_level(level))
