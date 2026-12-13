"""Provider-neutral AI workflow helpers."""
import json
import math
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")
_SECRET_KEYS = frozenset({"api_key", "apikey", "authorization", "password",
                          "secret", "access_token", "refresh_token", "token"})


def parse_object(text: str) -> dict:
    """Parse a JSON object or a single fenced JSON block; reject duplicate keys."""
    value = text.strip()
    lines = value.splitlines()
    if len(lines) >= 3 and lines[0].lower() in ("```json", "```") and lines[-1] == "```":
        value = "\n".join(lines[1:-1])

    def unique(pairs):
        obj = {}
        for key, item in pairs:
            if key in obj:
                raise ValueError(f"Duplicate JSON key: {key}")
            obj[key] = item
        return obj

    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    result = json.loads(value, object_pairs_hook=unique, parse_constant=reject_constant)
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    return result


def redact(value):
    """Return a redacted copy of JSON-like data; never mutate the input."""
    if isinstance(value, dict):
        return {
            key: "[REDACTED]" if isinstance(key, str)
            and key.lower().replace("-", "_") in _SECRET_KEYS else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value


def retry(operation: Callable[[], T], *, retry_on: tuple[type[Exception], ...],
          attempts: int = 3, initial_delay: float = 0.25,
          max_delay: float = 5.0, sleep: Callable[[float], None] = time.sleep) -> T:
    """Retry selected exceptions, with bounded exponential delay."""
    if not isinstance(attempts, int) or isinstance(attempts, bool) or attempts < 1:
        raise ValueError("attempts must be a positive integer")
    if not all(math.isfinite(x) and x >= 0 for x in (initial_delay, max_delay)):
        raise ValueError("delays must be finite and nonnegative")
    if not retry_on or not all(isinstance(e, type) and issubclass(e, Exception) for e in retry_on):
        raise ValueError("retry_on must contain Exception subclasses")
    delay = min(initial_delay, max_delay)
    for index in range(attempts):
        try:
            return operation()
        except retry_on:
            if index == attempts - 1:
                raise
            sleep(delay)
            delay = min(delay * 2, max_delay)
    raise AssertionError("unreachable")
