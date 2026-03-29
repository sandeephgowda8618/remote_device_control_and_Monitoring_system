"""CLI command handlers."""

from __future__ import annotations

from typing import Any

from controller.protocol.message_format import encode, make_command
from controller.server import device_manager as dm
from controller.server.command_tracker import add_command, snapshot
from controller.server.latency_instance import latency_monitor
from controller.server.latency_monitor import measure_latency
from controller.server.logger import log


def _parse_params(items: list[str]) -> dict[str, Any]:
    params: dict[str, Any] = {}
    for item in items:
        if item.startswith("--param"):
            item = item.split(" ", 1)[-1]
        if "=" not in item:
            continue
        key, value = item.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            continue
        if value.isdigit():
            params[key] = int(value)
        else:
            try:
                params[key] = float(value)
            except ValueError:
                if value.lower() in {"true", "false"}:
                    params[key] = value.lower() == "true"
                else:
                    params[key] = value
    return params


def list_devices() -> None:
    devices = dm.all_devices()
    if not devices:
        print("No connected devices.")
        return

    for device_id, info in devices:
        age = measure_latency(info["last_heartbeat"])
        print(
            f"{device_id:12} type={info['type']:<14} alive={info['alive']:<5} "
            f"last_heartbeat={age:5.1f}s last_status={info['last_status']}"
        )


def show_status(device_id: str) -> None:
    info = dm.get(device_id)
    if not info:
        print(f"{device_id} is not connected.")
        return

    age = measure_latency(info["last_heartbeat"])
    print(f"Device: {device_id}")
    print(f"Type: {info['type']}")
    print(f"Alive: {info['alive']}")
    print(f"Address: {info['addr']}")
    print(f"Heartbeat age: {age:.1f}s")
    print(f"Last status: {info['last_status']}")


def send_command(device_id: str, action: str, params: dict[str, Any]) -> None:
    conn = dm.get_conn(device_id)
    if conn is None:
        print(f"{device_id} is not connected.")
        return

    cmd = make_command(device_id, action, params)
    add_command(cmd)

    try:
        conn.sendall(encode(cmd))
        latency_monitor.record_send(cmd["cmd_id"])
        log("CMD", f"sent {cmd['cmd_id']} to {device_id} ({action})", "green")
        print(f"Command sent. cmd_id={cmd['cmd_id']}")
    except Exception as exc:
        print(f"Failed to send command: {exc}")


def show_pending() -> None:
    items = snapshot()
    if not items:
        print("No pending commands.")
        return

    for cmd_id, info in items.items():
        print(
            f"{cmd_id:8} device={info['device_id']:<12} "
            f"received={info['received']:<5} executed={info['executed']:<5} "
            f"retry_count={info['retry_count']} failed={info['failed']} "
            f"action={info['command']['action']}"
        )


def show_perf() -> None:
    data = latency_monitor.summary()
    for key, value in data.items():
        print(f"{key}: {value}")


def run_command(args) -> None:
    if args.subcommand == "list":
        list_devices()
    elif args.subcommand == "status":
        show_status(args.device_id)
    elif args.subcommand == "send":
        params = _parse_params(args.param)
        send_command(args.device_id, args.action, params)
    elif args.subcommand == "pending":
        show_pending()
    elif args.subcommand == "perf":
        show_perf()
    else:
        print("Unknown command.")
