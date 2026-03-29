"""Latency measurement helpers and performance tracking."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any


def measure_latency(start_time: float) -> float:
    """Return elapsed seconds from start_time until now."""
    return max(0.0, time.time() - start_time)


class LatencyMonitor:
    """Thread-safe command latency and performance tracker."""

    def __init__(self, log_file: str = "performance.log") -> None:
        self._lock = threading.Lock()
        self._sent_times: dict[str, float] = {}
        self._latencies: list[float] = []
        self._send_count = 0
        self._retransmissions = 0
        self._log_file = Path(log_file)

    def _append_log(self, line: str) -> None:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        self._log_file.parent.mkdir(parents=True, exist_ok=True)
        with self._log_file.open("a", encoding="utf-8") as fh:
            fh.write(f"[{timestamp}] {line}\n")

    def record_send(self, cmd_id: str) -> None:
        """Mark the start of latency measurement for a command."""
        with self._lock:
            self._sent_times[cmd_id] = time.time()
            self._send_count += 1
        self._append_log(f"SEND cmd_id={cmd_id}")

    def record_ack(self, cmd_id: str) -> float | None:
        """Stop latency timing for a command and persist the result."""
        with self._lock:
            start = self._sent_times.pop(cmd_id, None)
            if start is None:
                return None
            latency = max(0.0, time.time() - start)
            self._latencies.append(latency)

        self._append_log(f"ACK cmd_id={cmd_id} latency={latency:.4f}s")
        return latency

    def record_retransmission(self, cmd_id: str | None = None) -> None:
        """Track a retransmission event."""
        with self._lock:
            self._retransmissions += 1
        suffix = f" cmd_id={cmd_id}" if cmd_id else ""
        self._append_log(f"RETRANSMIT{suffix}")

    def summary(self) -> dict[str, Any]:
        """Return a stable summary even if no ACK has arrived yet."""
        with self._lock:
            latencies = list(self._latencies)
            send_count = self._send_count
            retransmissions = self._retransmissions
            pending = len(self._sent_times)

        if latencies:
            avg = sum(latencies) / len(latencies)
            mx = max(latencies)
            mn = min(latencies)
        else:
            avg = mx = mn = 0.0

        return {
            "sent_commands": send_count,
            "acked_commands": len(latencies),
            "pending_commands": pending,
            "retransmissions": retransmissions,
            "avg_latency": round(avg, 4),
            "max_latency": round(mx, 4),
            "min_latency": round(mn, 4),
        }
