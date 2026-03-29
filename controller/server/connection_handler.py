from __future__ import annotations

import socket

from controller.config.server_config import AUTH_TIMEOUT_SEC, AUTH_TOKEN
from controller.protocol.constants import (
    MSG_AUTH,
    MSG_COMMAND,
    MSG_HEARTBEAT,
    MSG_HEARTBEAT_ACK,
    MSG_RECEIVED_ACK,
    MSG_STATUS,
)
from controller.protocol.message_format import (
    decode,
    encode,
    make_auth_fail,
    make_auth_ok,
)
from controller.server import device_manager as dm
from controller.server.command_tracker import mark_executed, mark_received
from controller.server.latency_instance import latency_monitor
from controller.server.logger import log


def _recv_lines(conn: socket.socket):
    buffer = ""
    while True:
        chunk = conn.recv(1024)
        if not chunk:
            return
        buffer += chunk.decode("utf-8", errors="replace")
        while True:
            idx = buffer.find("\n")
            if idx == -1:
                break
            line = buffer[:idx].strip()
            buffer = buffer[idx + 1 :]
            if line:
                yield line


def handle_device(conn: socket.socket, addr):
    device_id = None
    authenticated = False

    try:
        conn.settimeout(AUTH_TIMEOUT_SEC)

        for raw_line in _recv_lines(conn):
            try:
                msg = decode(raw_line)
            except Exception as exc:
                log("WARN", f"Bad JSON from {addr}: {exc}", "yellow")
                continue

            msg_type = msg.get("msg_type")

            if not authenticated:
                if msg_type != MSG_AUTH:
                    conn.sendall(encode(make_auth_fail("AUTH required first")))
                    break

                if msg.get("token") != AUTH_TOKEN:
                    conn.sendall(encode(make_auth_fail("Invalid token")))
                    break

                device_id = msg.get("device_id")
                device_type = msg.get("device_type", "UNKNOWN")
                if not device_id:
                    conn.sendall(encode(make_auth_fail("Missing device_id")))
                    break

                dm.register(device_id, conn, device_type, addr)
                conn.sendall(encode(make_auth_ok(device_id)))
                authenticated = True
                conn.settimeout(None)
                log("AUTH", f"{device_id} connected from {addr[0]}:{addr[1]}", "green")
                continue

            if msg_type == MSG_HEARTBEAT_ACK:
                if msg.get("device_id"):
                    dm.update_heartbeat(msg["device_id"])
                continue

            if msg_type == MSG_RECEIVED_ACK:
                cmd_id = msg.get("cmd_id")
                if cmd_id:
                    mark_received(cmd_id)
                    latency_monitor.record_ack(cmd_id)
                log(
                    "ACK",
                    f"{msg.get('device_id')} received {cmd_id}"
                    + (f" seq={msg.get('seq_no')}" if msg.get('seq_no') is not None else "")
                    + (f" ack={msg.get('ack_no')}" if msg.get('ack_no') is not None else ""),
                    "yellow",
                )
                continue

            if msg_type == MSG_STATUS:
                dev_id = msg.get("device_id") or device_id
                state = msg.get("state", {})
                dm.update_status(dev_id, state)

                cmd_id = msg.get("cmd_id")
                if cmd_id:
                    mark_executed(cmd_id, state)

                log("STAT", f"{dev_id} -> {state}", "blue")
                continue

            if msg_type == MSG_COMMAND:
                log("WARN", f"Devices should not send COMMAND messages: {msg}", "yellow")
                continue

            if msg_type == MSG_HEARTBEAT:
                continue

            log("WARN", f"Unknown message from {device_id or addr}: {msg}", "yellow")

    except socket.timeout:
        log("AUTH", f"Authentication timed out from {addr}", "red")
    except Exception as exc:
        log("ERR", f"{addr}: {exc}", "red")
    finally:
        if device_id:
            dm.unregister(device_id)
            log("DISC", f"{device_id} disconnected", "red")
        try:
            conn.close()
        except Exception:
            pass
