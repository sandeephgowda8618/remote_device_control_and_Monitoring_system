"""Argument parsing for the controller CLI."""

from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="controller", description="Remote device controller CLI")
    sub = parser.add_subparsers(dest="subcommand", required=True)

    sub.add_parser("list", help="List connected devices")
    sub.add_parser("pending", help="Show pending commands")
    sub.add_parser("perf", help="Show performance statistics")

    status_p = sub.add_parser("status", help="Show a device status")
    status_p.add_argument("device_id", help="Device ID")

    send_p = sub.add_parser("send", help="Send a command to a device")
    send_p.add_argument("device_id", help="Device ID")
    send_p.add_argument("action", help="Command action, e.g. TURN_ON")
    send_p.add_argument(
        "--param",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="Optional command parameter; may be repeated",
    )

    return parser
