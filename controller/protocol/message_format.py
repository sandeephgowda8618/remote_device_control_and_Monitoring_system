"""
Message builders and encode / decode helpers.
Usage:
    import make_command, encode, decode
"""

import json
import uuid
import time

from controller.protocol.constants import (
    MSG_AUTH, MSG_AUTH_OK, MSG_AUTH_FAIL,
    MSG_COMMAND, MSG_RECEIVED_ACK, MSG_STATUS,
    MSG_HEARTBEAT, MSG_HEARTBEAT_ACK,
    AUTH_TOKEN,
)


#  Helpers 

def new_cmd_id() -> str:
    """Generate a short unique command ID (8 hex chars)."""
    return str(uuid.uuid4())[:8]


def now() -> float:
    """Current Unix timestamp."""
    return time.time()


def encode(msg: dict) -> bytes:
    """Serialize a message dict to newline-terminated UTF-8 bytes."""
    return (json.dumps(msg) + "\n").encode("utf-8")


def decode(raw: str) -> dict:
    """Deserialize a newline-stripped string back to a message dict."""
    return json.loads(raw.strip())


#  Message Builders ─

def make_auth(device_id: str, device_type: str) -> dict:
    return {
        "msg_type":    MSG_AUTH,
        "device_id":   device_id,
        "device_type": device_type,
        "token":       AUTH_TOKEN,
        "timestamp":   now(),
    }


def make_auth_ok(device_id: str) -> dict:
    return {
        "msg_type":  MSG_AUTH_OK,
        "device_id": device_id,
        "timestamp": now(),
    }


def make_auth_fail(reason: str) -> dict:
    return {
        "msg_type":  MSG_AUTH_FAIL,
        "reason":    reason,
        "timestamp": now(),
    }


def make_command(device_id: str, action: str, params: dict = None) -> dict:
    return {
        "msg_type":  MSG_COMMAND,
        "cmd_id":    new_cmd_id(),
        "device_id": device_id,
        "action":    action,
        "params":    params or {},
        "timestamp": now(),
    }


def make_received_ack(cmd_id: str, device_id: str) -> dict:
    return {
        "msg_type":  MSG_RECEIVED_ACK,
        "cmd_id":    cmd_id,
        "device_id": device_id,
        "timestamp": now(),
    }


def make_status(device_id: str, state: dict) -> dict:
    return {
        "msg_type":  MSG_STATUS,
        "device_id": device_id,
        "state":     state,
        "timestamp": now(),
    }


def make_heartbeat(source: str) -> dict:
    return {
        "msg_type":  MSG_HEARTBEAT,
        "source":    source,
        "timestamp": now(),
    }


def make_heartbeat_ack(device_id: str) -> dict:
    return {
        "msg_type":  MSG_HEARTBEAT_ACK,
        "device_id": device_id,
        "timestamp": now(),
    }