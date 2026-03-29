"""CLI entry point."""

from __future__ import annotations

import shlex
import sys

from controller.cli.commands import run_command
from controller.cli.parser import build_parser


def cli_loop() -> None:
    parser = build_parser()
    print("Remote Device Controller CLI")
    print(
        "Commands: list | status <device_id> | send <device_id> <action> [--param k=v] | pending | perf | exit"
    )

    while True:
        try:
            line = input("controller> ").strip()
        except EOFError:
            break
        except KeyboardInterrupt:
            print()
            break

        if not line:
            continue
        if line.lower() in {"exit", "quit"}:
            break
        if line.lower() in {"help", "?"}:
            parser.print_help()
            continue

        try:
            args = parser.parse_args(shlex.split(line))
            run_command(args)
        except SystemExit:
            continue


def main() -> None:
    if len(sys.argv) > 1:
        parser = build_parser()
        args = parser.parse_args()
        run_command(args)
    else:
        cli_loop()


if __name__ == "__main__":
    main()
