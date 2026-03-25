"""Simple LED device simulator that speaks the project protocol."""

from __future__ import annotations

import os
import socket
import threading
import time

from controller.config.server_config import AUTH_TOKEN, HOST, PORT, HEARTBEAT_EVERY_SEC
from controller.protocol.constants import (
    MSG_AUTH_OK,
    MSG_COMMAND,
    MSG_HEARTBEAT,
    MSG_HEARTBEAT_ACK,
)
from controller.protocol.message_format import (
    decode,
    encode,
    make_auth,
    make_heartbeat_ack,
    make_received_ack,
    make_status,
)

DEVICE_ID = os.getenv("LED_DEVICE_ID", "led1")
DEVICE_TYPE = "LED"


class LEDDevice:
    def __init__(self) -> None:
        self.state = "OFF"
        self.sock: socket.socket | None = None
        self.lock = threading.Lock()
        self.running = True

    def connect(self) -> None:
        while self.running:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.connect((HOST, PORT))
                self.sock = sock
                self.send(make_auth(DEVICE_ID, DEVICE_TYPE))
                self.listen_loop()
            except Exception:
                time.sleep(2)

    def send(self, msg: dict) -> None:
        with self.lock:
            if self.sock is not None:
                self.sock.sendall(encode(msg))

    def listen_loop(self) -> None:
        assert self.sock is not None
        buffer = ""

        while self.running:
            data = self.sock.recv(1024)
            if not data:
                raise ConnectionError("server disconnected")

            buffer += data.decode("utf-8", errors="replace")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                line = line.strip()
                if not line:
                    continue

                try:
                    msg = decode(line)
                except Exception:
                    continue

                msg_type = msg.get("msg_type")

                if msg_type == MSG_AUTH_OK:
                    print("LED device authenticated.")

                elif msg_type == MSG_HEARTBEAT:
                    self.send(make_heartbeat_ack(DEVICE_ID))

                elif msg_type == MSG_COMMAND:
                    self.handle_command(msg)

    def handle_command(self, msg: dict) -> None:
        cmd_id = msg.get("cmd_id", "")
        action = msg.get("action", "")
        params = msg.get("params", {})

        self.send(make_received_ack(cmd_id, DEVICE_ID))

        success = True
        message = "ok"

        if action == "TURN_ON":
            self.state = "ON"
            print("LED turned ON")
        elif action == "TURN_OFF":
            self.state = "OFF"
            print("LED turned OFF")
        elif action == "TOGGLE":
            self.state = "OFF" if self.state == "ON" else "ON"
            print(f"LED toggled to {self.state}")
        else:
            success = False
            message = f"unsupported action: {action}"

        state = {"led": self.state, "params": params}
        self.send(make_status(DEVICE_ID, state, cmd_id=cmd_id, success=success, message=message))


def main() -> None:
    print(f"LED simulator connecting to {HOST}:{PORT} ...")
    LEDDevice().connect()


if __name__ == "__main__":
    main()