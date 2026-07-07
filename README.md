# IoT Sensor Monitor

A small, self-contained IoT project that reads temperature & humidity from a
DHT22 sensor and publishes the readings to an MQTT broker. It ships with a
**simulated sensor** so you can run and test the whole pipeline on any machine —
no hardware required.

## Features

- 🌡️ Reads temperature & humidity (real DHT22 or a built-in simulator)
- 📡 Publishes JSON readings to any MQTT broker (e.g. Mosquitto, HiveMQ)
- ⚙️ Simple JSON/env configuration
- 🔁 Configurable polling interval
- ✅ Unit tests, no hardware needed

## Architecture

```
┌──────────────┐     reading     ┌───────────────┐   JSON over   ┌─────────────┐
│  SensorReader │ ─────────────▶ │ MqttPublisher  │ ───MQTT────▶ │   Broker    │
│ (DHT22 / sim) │                 │               │               │ (Mosquitto) │
└──────────────┘                 └───────────────┘               └─────────────┘
```

## Quick start

```bash
pip install -r requirements.txt
cp config.example.json config.json   # edit broker host if needed
python -m iot_monitor.main
```

By default it uses the **simulated** sensor and prints readings to stdout, so it
runs anywhere.

## Configuration

See [`config.example.json`](config.example.json). Every key can also be
overridden with an environment variable (e.g. `MQTT_HOST`, `SENSOR_TYPE`,
`INTERVAL_SECONDS`).

## Running the tests

```bash
python -m pytest
```

## License

MIT — see [LICENSE](LICENSE).
