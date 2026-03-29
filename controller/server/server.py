"""
TCP server entry point.
"""
from __future__ import annotations

import os
import socket
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from controller.cli.cli import cli_loop
from controller.config.server_config import (
    COMMAND_ACK_TIMEOUT_SEC,
    COMMAND_MAX_RETRIES,
    COMMAND_RETRY_INTERVAL_SEC,
    HEARTBEAT_EVERY_SEC,
    HEARTBEAT_TIMEOUT_SEC,
    HOST,
    PORT,
)
from controller.protocol.message_format import encode, make_heartbeat
from controller.server import device_manager as dm
from controller.server.command_tracker import bump_retry, mark_failed, pending_items
from controller.server.connection_handler import handle_device
from controller.server.latency_instance import latency_monitor
from controller.server.latency_monitor import measure_latency
from controller.server.logger import log


def _send(conn: socket.socket, msg: dict) -> bool:
    try:
        conn.sendall(encode(msg))
        return True
    except Exception:
        return False


def _accept_loop(server_sock: socket.socket):
    while True:
        conn, addr = server_sock.accept()
        threading.Thread(target=handle_device, args=(conn, addr), daemon=True).start()


def _heartbeat_loop():
    while True:
        time.sleep(HEARTBEAT_EVERY_SEC)
        for dev_id, info in dm.all_devices():
            ok = _send(info["conn"], make_heartbeat("controller"))
            if ok:
                log("HB", f"ping -> {dev_id}", "cyan")

            elapsed = time.time() - info["last_heartbeat"]
            if elapsed > HEARTBEAT_EVERY_SEC + HEARTBEAT_TIMEOUT_SEC:
                dm.mark_stale(dev_id)
                log("HB", f"{dev_id} missed heartbeat ({elapsed:.1f}s)", "red")


def _retry_loop():
    while True:
        time.sleep(COMMAND_RETRY_INTERVAL_SEC)

        for cmd_id, info in pending_items():
            if info.get("executed") or info.get("failed"):
                continue

            elapsed = time.time() - info["last_sent"]
            if elapsed < COMMAND_ACK_TIMEOUT_SEC:
                continue

            if info["retry_count"] >= COMMAND_MAX_RETRIES:
                mark_failed(cmd_id, "max retries reached")
                log("CMD", f"{cmd_id} failed: max retries reached", "red")
                continue

            conn = dm.get_conn(info["device_id"])
            if conn is None:
                continue

            if _send(conn, info["command"]):
                bump_retry(cmd_id)
                latency_monitor.record_retransmission(cmd_id)
                age = measure_latency(info["timestamp"])
                log("CMD", f"retry {cmd_id} to {info['device_id']} (age {age:.2f}s)", "yellow")


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(10)

    log("BOOT", f"Controller listening on {HOST}:{PORT}", "green")

    threading.Thread(target=_accept_loop, args=(server,), daemon=True).start()
    threading.Thread(target=_heartbeat_loop, daemon=True).start()
    threading.Thread(target=_retry_loop, daemon=True).start()

    try:
        cli_loop()
    except KeyboardInterrupt:
        pass
    finally:
        try:
            server.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
