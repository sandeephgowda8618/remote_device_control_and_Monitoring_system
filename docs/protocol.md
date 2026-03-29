# Protocol

Messages are newline-delimited JSON objects with these core fields:

- `type`: message category such as `register`, `command`, `telemetry`, or `heartbeat`
- `device_id`: unique device identifier
- `payload`: message body
- `timestamp`: sender-side timestamp
