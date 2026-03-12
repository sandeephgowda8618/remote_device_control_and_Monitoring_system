from controller.server.device_manager import DeviceManager


def test_device_manager_registers_device() -> None:
    manager = DeviceManager()
    manager.register("led-1", {"kind": "led"})
    assert manager.list_devices() == ["led-1"]
