#!/usr/bin/env bash
set -e

python3 simulations/simulated_led_device.py &
python3 simulations/simulated_temp_device.py &
wait
