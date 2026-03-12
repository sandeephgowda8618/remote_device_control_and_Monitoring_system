"""Latency measurement helpers."""

import time


def measure_latency(start_time: float | None = None) -> float:
    baseline = start_time if start_time is not None else time.time()
    return max(0.0, time.time() - baseline)
