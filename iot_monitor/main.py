"""Entry point: read the sensor on an interval and publish each reading."""

from __future__ import annotations

import signal
import time

from .config import Config
from .publisher import build_publisher
from .sensor import build_sensor

_running = True


def _stop(_signum, _frame) -> None:
    global _running
    _running = False


def run(config: Config | None = None) -> None:
    cfg = config or Config.load()
    sensor = build_sensor(cfg.sensor_type)
    publisher = build_publisher(
        cfg.mqtt_host,
        port=cfg.mqtt_port,
        topic=cfg.mqtt_topic,
        username=cfg.mqtt_username or None,
        password=cfg.mqtt_password or None,
    )

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    print(
        f"[iot-monitor] sensor={cfg.sensor_type} "
        f"target={'mqtt://' + cfg.mqtt_host if cfg.mqtt_host else 'stdout'} "
        f"interval={cfg.interval_seconds}s"
    )

    try:
        while _running:
            try:
                reading = sensor.read()
                publisher.publish(reading)
            except RuntimeError as exc:
                # Transient sensor hiccup — log and retry next tick.
                print(f"[iot-monitor] read error: {exc}")
            time.sleep(cfg.interval_seconds)
    finally:
        publisher.close()
        print("[iot-monitor] stopped")


if __name__ == "__main__":
    run()
