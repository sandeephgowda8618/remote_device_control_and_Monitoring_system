"""
Thread-safe device registry.

Stores connected device state and exposes helper functions
for registration, lookup, update, and removal.
"""

import threading
import time

# Registry 
# { device_id: { conn, type, addr, last_heartbeat, alive, last_status } }
_registry: dict = {}
_lock = threading.Lock()


# Registration 

def register(device_id: str, conn, device_type: str, addr: tuple):
    """Add a newly authenticated device to the registry."""
    with _lock:
        _registry[device_id] = {
            "conn":            conn,
            "type":            device_type,
            "addr":            addr,
            "last_heartbeat":  time.time(),
            "alive":           True,
            "last_status":     {},
        }


def unregister(device_id: str):
    """Remove a device from the registry (on disconnect)."""
    with _lock:
        _registry.pop(device_id, None)


# Lookup 

def get(device_id: str) -> dict | None:
    """Return a copy of the device entry, or None if not found."""
    with _lock:
        info = _registry.get(device_id)
        return dict(info) if info else None


def all_devices() -> list[tuple[str, dict]]:
    """Return a snapshot list of (device_id, info) pairs."""
    with _lock:
        return [(k, dict(v)) for k, v in _registry.items()]


def is_connected(device_id: str) -> bool:
    with _lock:
        return device_id in _registry


# Updates 
def update_heartbeat(device_id: str):
    """Record a successful heartbeat response."""
    with _lock:
        if device_id in _registry:
            _registry[device_id]["last_heartbeat"] = time.time()
            _registry[device_id]["alive"] = True


def update_status(device_id: str, state: dict):
    """Store the latest STATUS report from a device."""
    with _lock:
        if device_id in _registry:
            _registry[device_id]["last_status"] = state


def mark_stale(device_id: str):
    """Flag a device as unresponsive (missed heartbeat)."""
    with _lock:
        if device_id in _registry:
            _registry[device_id]["alive"] = False


def get_conn(device_id: str):
    """Return the raw socket for a device, or None."""
    with _lock:
        info = _registry.get(device_id)
        return info["conn"] if info else None