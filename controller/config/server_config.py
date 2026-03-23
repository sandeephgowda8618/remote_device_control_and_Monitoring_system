"""
Single source of truth for all runtime configuration.
Every other module imports from here — no hardcoded values elsewhere.

To override at runtime, set environment variables before starting:
    export IOT_HOST=0.0.0.0
    export IOT_PORT=9001
"""

import os

# Network HOST = os.getenv("IOT_HOST", "127.0.0.1")
PORT = int(os.getenv("IOT_PORT", "9000"))

# Auth 
AUTH_TOKEN = os.getenv("IOT_AUTH_TOKEN", "iot-secret-2026")

# Timeouts 
AUTH_TIMEOUT_SEC      = 5     # seconds to wait for AUTH on new connection
HEARTBEAT_EVERY_SEC   = 10    # interval between heartbeat pings
HEARTBEAT_TIMEOUT_SEC = 5     # how long to wait for HEARTBEAT_ACK
STATUS_EVERY_SEC      = 8     # how often devices send a STATUS report