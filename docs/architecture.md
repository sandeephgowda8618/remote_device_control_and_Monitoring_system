# Architecture

The system consists of a Python controller, device clients, and optional simulated devices.

- The server accepts device connections and stores runtime metadata.
- The CLI sends commands to the server.
- Devices and simulations exchange JSON messages using a shared protocol.
