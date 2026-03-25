"""Latency measurement helpers."""

from __future__ import annotations

import time


def measure_latency(start_time: float) -> float:
    return max(0.0, time.time() - start_time)