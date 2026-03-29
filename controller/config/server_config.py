"""
Single source of truth for all runtime configuration.
Override with environment variables before starting the app.
"""

from __future__ import annotations

import os


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


HOST = os.getenv("IOT_HOST", "127.0.0.1")
PORT = _int_env("IOT_PORT", 9000)

AUTH_TOKEN = os.getenv("IOT_AUTH_TOKEN", "iot-secret-2026")

AUTH_TIMEOUT_SEC = _int_env("IOT_AUTH_TIMEOUT_SEC", 5)
HEARTBEAT_EVERY_SEC = _int_env("IOT_HEARTBEAT_EVERY_SEC", 10)
HEARTBEAT_TIMEOUT_SEC = _int_env("IOT_HEARTBEAT_TIMEOUT_SEC", 5)

COMMAND_ACK_TIMEOUT_SEC = _int_env("IOT_COMMAND_ACK_TIMEOUT_SEC", 5)
COMMAND_MAX_RETRIES = _int_env("IOT_COMMAND_MAX_RETRIES", 3)
COMMAND_RETRY_INTERVAL_SEC = _int_env("IOT_COMMAND_RETRY_INTERVAL_SEC", 3)