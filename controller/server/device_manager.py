"""Track connected devices and their metadata."""


class DeviceManager:
    def __init__(self) -> None:
        self.devices = {}

    def register(self, device_id: str, metadata: dict) -> None:
        self.devices[device_id] = metadata

    def list_devices(self) -> list[str]:
        return sorted(self.devices.keys())
