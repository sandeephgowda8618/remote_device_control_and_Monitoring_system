from controller.protocol.message_format import encode_message


def test_encode_message_contains_type() -> None:
    message = encode_message("register", "led-1", {"status": "ready"})
    assert '"type": "register"' in message
