from controller.server import command_tracker as ct
from controller.server import device_manager as dm


class DummyConn:
    def __init__(self):
        self.sent = []

    def sendall(self, data: bytes) -> None:
        self.sent.append(data)


def setup_function() -> None:
    dm.clear()
    ct.clear()


def test_device_manager_registers_device() -> None:
    conn = DummyConn()
    dm.register("led-1", conn, "LED", ("127.0.0.1", 10001))
    assert dm.is_connected("led-1") is True
    info = dm.get("led-1")
    assert info is not None
    assert info["type"] == "LED"
    dm.unregister("led-1")
    assert dm.is_connected("led-1") is False


def test_command_tracker_add_and_mark() -> None:
    cmd = {
        "cmd_id": "abcd1234",
        "device_id": "led-1",
        "action": "TURN_ON",
        "params": {},
        "timestamp": 1.0,
    }
    ct.add_command(cmd)
    assert ct.get("abcd1234") is not None
    ct.mark_received("abcd1234")
    ct.mark_executed("abcd1234", {"led": "ON"})
    item = ct.get("abcd1234")
    assert item is not None
    assert item["received"] is True
    assert item["executed"] is True
    assert item["state"] == {"led": "ON"}