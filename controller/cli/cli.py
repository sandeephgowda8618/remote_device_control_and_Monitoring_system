"""CLI entry point."""

from controller.cli.commands import run_command
from controller.cli.parser import build_parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    run_command(args)


if __name__ == "__main__":
    main()
