from controller.protocol.message_format import decode, encode, make_command, make_status


def test_encode_decode_roundtrip() -> None:
    msg = make_command("led1", "TURN_ON", {"duration": 2})
    raw = encode(msg).decode("utf-8")
    parsed = decode(raw)
    assert parsed["msg_type"] == "COMMAND"
    assert parsed["device_id"] == "led1"
    assert parsed["action"] == "TURN_ON"
    assert parsed["params"]["duration"] == 2


def test_status_includes_cmd_id_when_provided() -> None:
    msg = make_status("temp1", {"temperature_c": 30.2}, cmd_id="abcd1234", success=True)
    assert msg["cmd_id"] == "abcd1234"
    assert msg["success"] is True
    assert msg["state"]["temperature_c"] == 30.2