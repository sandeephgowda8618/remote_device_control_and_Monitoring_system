"""Argument parsing for the controller CLI."""

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Remote device controller CLI")
    parser.add_argument("command", nargs="?", default="list", help="Command to execute")
    return parser
