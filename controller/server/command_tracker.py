from __future__ import annotations

import threading
import time
from typing import Any

_lock = threading.Lock()
_pending: dict[str, dict[str, Any]] = {}


def clear() -> None:
    with _lock:
        _pending.clear()


def add_command(cmd: dict[str, Any]) -> None:
    with _lock:
        _pending[cmd["cmd_id"]] = {
            "command": cmd,
            "device_id": cmd["device_id"],
            "timestamp": time.time(),
            "last_sent": time.time(),
            "retry_count": 0,
            "received": False,
            "executed": False,
            "failed": False,
            "state": None,
            "failure_reason": None,
        }


def mark_received(cmd_id: str) -> None:
    with _lock:
        if cmd_id in _pending:
            _pending[cmd_id]["received"] = True
            _pending[cmd_id]["received_at"] = time.time()


def mark_executed(cmd_id: str, state: dict[str, Any] | None = None) -> None:
    with _lock:
        if cmd_id in _pending:
            _pending[cmd_id]["executed"] = True
            _pending[cmd_id]["executed_at"] = time.time()
            if state is not None:
                _pending[cmd_id]["state"] = state


def mark_failed(cmd_id: str, reason: str) -> None:
    with _lock:
        if cmd_id in _pending:
            _pending[cmd_id]["failed"] = True
            _pending[cmd_id]["failure_reason"] = reason
            _pending[cmd_id]["failed_at"] = time.time()


def bump_retry(cmd_id: str) -> None:
    with _lock:
        if cmd_id in _pending:
            _pending[cmd_id]["retry_count"] += 1
            _pending[cmd_id]["last_sent"] = time.time()


def get(cmd_id: str) -> dict[str, Any] | None:
    with _lock:
        item = _pending.get(cmd_id)
        return dict(item) if item else None


def snapshot() -> dict[str, dict[str, Any]]:
    with _lock:
        return {k: dict(v) for k, v in _pending.items()}


def pending_items() -> list[tuple[str, dict[str, Any]]]:
    with _lock:
        return [(k, dict(v)) for k, v in _pending.items()]