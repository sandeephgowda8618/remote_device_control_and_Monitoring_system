"""
Thread-safe device registry.
"""

from __future__ import annotations

import threading
import time
from typing import Any

_registry: dict[str, dict[str, Any]] = {}
_lock = threading.Lock()


def clear() -> None:
    with _lock:
        _registry.clear()


def register(device_id: str, conn, device_type: str, addr: tuple[str, int]) -> None:
    """Add or replace a device in the registry."""
    with _lock:
        _registry[device_id] = {
            "conn": conn,
            "type": device_type,
            "addr": addr,
            "last_heartbeat": time.time(),
            "alive": True,
            "last_status": {},
            "last_status_time": None,
        }


def unregister(device_id: str) -> None:
    with _lock:
        _registry.pop(device_id, None)


def get(device_id: str) -> dict[str, Any] | None:
    with _lock:
        info = _registry.get(device_id)
        return dict(info) if info else None


def all_devices() -> list[tuple[str, dict[str, Any]]]:
    with _lock:
        return [(device_id, dict(info)) for device_id, info in _registry.items()]


def is_connected(device_id: str) -> bool:
    with _lock:
        return device_id in _registry


def update_heartbeat(device_id: str) -> None:
    with _lock:
        if device_id in _registry:
            _registry[device_id]["last_heartbeat"] = time.time()
            _registry[device_id]["alive"] = True


def update_status(device_id: str, state: dict[str, Any]) -> None:
    with _lock:
        if device_id in _registry:
            _registry[device_id]["last_status"] = state
            _registry[device_id]["last_status_time"] = time.time()


def mark_stale(device_id: str) -> None:
    with _lock:
        if device_id in _registry:
            _registry[device_id]["alive"] = False


def get_conn(device_id: str):
    with _lock:
        info = _registry.get(device_id)
        return info["conn"] if info else None