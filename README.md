# Remote Device Control and Monitoring System

Python-based controller and simulation project for remotely managing simple IoT-style devices over a lightweight custom protocol.

## Structure

```text
remote_device_control_and_Monitoring_system/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── .env.example
├── assets/
├── docs/
├── controller/
├── devices/
├── simulations/
├── scripts/
└── tests/
```

## Components

- `controller/server/`: core server, device tracking, connection handling, and latency checks.
- `controller/cli/`: command-line interface for interacting with registered devices.
- `controller/protocol/`: protocol constants and message serialization helpers.
- `devices/`: Arduino sketches for LED and temperature sensor nodes.
- `simulations/`: Python simulators for local testing without hardware.
- `docs/`: architecture, protocol, and demo notes.
- `tests/`: basic protocol and server tests.

## Quick Start

1. Create and activate a virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Start the server with `bash scripts/run_server.sh`.
4. Run the CLI with `bash scripts/run_cli.sh`.
5. Launch simulated devices for local testing.

## Status

This repository is scaffolded for coursework and can be extended with real socket handling, hardware integration, and richer CLI workflows.
