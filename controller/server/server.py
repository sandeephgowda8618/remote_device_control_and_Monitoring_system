"""
TCP server entry point.

Responsibilities:
  • Bind and listen on HOST:PORT
  • Spawn a daemon thread per accepted connection → connection_handler
  • Run the heartbeat loop in a background thread
  • Start the CLI (imported from controller/cli/cli.py)

Run:
    python -m controller.server.server
  or (from project root):
    python controller/server/server.py
"""

import sys
import os

# Allow running directly from the server/ subdirectory
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import socket
import threading
import time

from controller.config.settings import (
    HOST, PORT, HEARTBEAT_EVERY_SEC, HEARTBEAT_TIMEOUT_SEC,
)
from controller.protocol.message_format import make_heartbeat, encode
from controller.server.connection_handler import handle_device
from controller.server import device_manager as dm
from controller.server.logger import log


# Send helper 
def _send(conn: socket.socket, msg: dict):
    try:
        conn.sendall(encode(msg))
    except Exception:
        pass


# Heartbeat loop 

def _heartbeat_loop():
    """Ping every connected device every HEARTBEAT_EVERY_SEC seconds."""
    while True:
        time.sleep(HEARTBEAT_EVERY_SEC)

        for dev_id, info in dm.all_devices():
            _send(info["conn"], make_heartbeat("controller"))
            log("HB  ", f"→ ping {dev_id}", "yellow")

            elapsed = time.time() - info["last_heartbeat"]
            if elapsed > HEARTBEAT_EVERY_SEC + HEARTBEAT_TIMEOUT_SEC:
                log("HB  ", f"⚠ {dev_id} missed heartbeat ({elapsed:.1f}s)", "red")
                dm.mark_stale(dev_id)


# Accept loop 
def _accept_loop(server_sock: socket.socket):
    """Block-accept new connections and hand each off to a daemon thread."""
    while True:
        conn, addr = server_sock.accept()
        t = threading.Thread(
            target=handle_device, args=(conn, addr), daemon=True
        )
        t.start()


# Main 

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(10)
    log("BOOT", f"Controller listening on {HOST}:{PORT}", "green")

    threading.Thread(target=_accept_loop,   args=(server,), daemon=True).start()
    threading.Thread(target=_heartbeat_loop,               daemon=True).start()

    # Import here to avoid circular imports at module load time
    from controller.cli.cli import cli_loop
    cli_loop()


if __name__ == "__main__":
    main()