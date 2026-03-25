#!/usr/bin/env bash
set -e

python3 simulations/simulated_led_device.py &
LED_PID=$!

python3 simulations/simulated_temp_device.py &
TEMP_PID=$!

trap "kill $LED_PID $TEMP_PID 2>/dev/null || true" EXIT
wait