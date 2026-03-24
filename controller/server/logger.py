from __future__ import annotations

from datetime import datetime

_RESET = "\033[0m"
_COLORS = {
    "red": "\033[31m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "blue": "\033[34m",
    "cyan": "\033[36m",
    "magenta": "\033[35m",
}


def log(tag: str, message: str, color: str | None = None) -> None:
    stamp = datetime.now().strftime("%H:%M:%S")
    prefix = f"[{stamp}] [{tag}]"
    if color and color in _COLORS:
        print(f"{_COLORS[color]}{prefix} {message}{_RESET}")
    else:
        print(f"{prefix} {message}")