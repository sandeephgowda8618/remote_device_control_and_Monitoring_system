"""Message serialization utilities."""

import json


def encode_message(message_type: str, device_id: str, payload: dict) -> str:
    return json.dumps(
        {
            "type": message_type,
            "device_id": device_id,
            "payload": payload,
        }
    )
