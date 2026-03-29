"""Simple temperature device simulator that speaks the project protocol."""

from __future__ import annotations

import math
import os
import socket
import time

from controller.config.server_config import HOST, PORT
from controller.protocol.constants import MSG_AUTH_OK, MSG_COMMAND, MSG_HEARTBEAT
from controller.protocol.message_format import (
    decode,
    encode,
    make_auth,
    make_heartbeat_ack,
    make_received_ack,
    make_status,
)

DEVICE_ID = os.getenv("TEMP_DEVICE_ID", "temp1")
DEVICE_TYPE = "TEMP_SENSOR"


class TempDevice:
    def __init__(self) -> None:
        self.sock: socket.socket | None = None
        self.running = True
        self.last_report = 0.0
        self.report_interval = 2.0
        self.last_value = 0.0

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
        if self.sock is not None:
            self.sock.sendall(encode(msg))

    def current_reading(self) -> dict:
        raw = int(450 + 100 * math.sin(time.time() / 3.0))
        celsius = round((raw / 1023.0) * 100, 2)
        self.last_value = celsius
        return {"temperature_raw": raw, "temperature_c": celsius}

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
                    print("Temperature device authenticated.")

                elif msg_type == MSG_HEARTBEAT:
                    self.send(make_heartbeat_ack(DEVICE_ID))

                elif msg_type == MSG_COMMAND:
                    self.handle_command(msg)

            if time.time() - self.last_report >= self.report_interval:
                state = self.current_reading()
                self.send(make_status(DEVICE_ID, state, success=True, message="periodic reading"))
                self.last_report = time.time()

    def handle_command(self, msg: dict) -> None:
        cmd_id = msg.get("cmd_id", "")
        action = msg.get("action", "")
        params = msg.get("params", {})

        self.send(make_received_ack(cmd_id, DEVICE_ID))

        success = True
        message = "ok"
        state = self.current_reading()

        if action == "READ_NOW":
            message = "measurement sent"
        elif action == "SET_INTERVAL":
            interval = params.get("seconds")
            try:
                if interval is not None:
                    self.report_interval = max(0.5, float(interval))
                    message = f"interval set to {self.report_interval}"
                else:
                    success = False
                    message = "missing seconds parameter"
            except Exception:
                success = False
                message = "invalid seconds parameter"
        else:
            message = f"sampled reading for action {action}"

        self.send(make_status(DEVICE_ID, state, cmd_id=cmd_id, success=success, message=message))


def main() -> None:
    print(f"Temperature simulator connecting to {HOST}:{PORT} ...")
    TempDevice().connect()


if __name__ == "__main__":
    main()