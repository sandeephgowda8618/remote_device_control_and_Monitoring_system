"""Message serialization utilities."""

import json
import struct
from typing import Dict, Any

from .constants import MESSAGE_TYPES

HEADER_SIZE = 4


def encode_message(
    message_type: str,
    device_id: str,
    timestamp: float,
    payload: Dict[str, Any],
) -> bytes:

    if message_type not in MESSAGE_TYPES:
        raise ValueError(f"Invalid message type: {message_type}")

    message = {
        "type": message_type,
        "device_id": device_id,
        "timestamp": timestamp,
        "payload": payload,
    }

    json_bytes = json.dumps(message).encode()

    header = struct.pack(">I", len(json_bytes))

    return header + json_bytes


def decode_message(data: bytes) -> Dict[str, Any]:

    try:
        message = json.loads(data.decode())
    except json.JSONDecodeError as e:
        raise ValueError("Invalid JSON message") from e

    validate_message(message)

    return message


def validate_message(message: Dict[str, Any]) -> None:

    required = {"type", "device_id", "timestamp", "payload"}

    missing = required - message.keys()
    if missing:
        raise ValueError(f"Missing fields: {missing}")

    if message["type"] not in MESSAGE_TYPES:
        raise ValueError(f"Invalid message type: {message['type']}")