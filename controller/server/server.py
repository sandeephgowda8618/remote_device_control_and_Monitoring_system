"""Main server entry point."""

from controller.server.device_manager import DeviceManager


class RemoteDeviceServer:
    def __init__(self, host: str = "127.0.0.1", port: int = 9000) -> None:
        self.host = host
        self.port = port
        self.device_manager = DeviceManager()

    def start(self) -> None:
        print(f"Server listening on {self.host}:{self.port}")


if __name__ == "__main__":
    RemoteDeviceServer().start()
