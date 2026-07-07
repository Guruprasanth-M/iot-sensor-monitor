"""Load configuration from a JSON file with environment-variable overrides."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Config:
    sensor_type: str = "sim"
    interval_seconds: float = 5.0
    mqtt_host: str = ""
    mqtt_port: int = 1883
    mqtt_topic: str = "sensors/dht22"
    mqtt_username: str = ""
    mqtt_password: str = ""

    @classmethod
    def load(cls, path: str | os.PathLike | None = "config.json") -> "Config":
        """Load config from ``path`` (if present) then apply env overrides."""

        data: dict = {}
        if path and Path(path).is_file():
            data = json.loads(Path(path).read_text())

        mqtt = data.get("mqtt", {})
        cfg = cls(
            sensor_type=data.get("sensor_type", cls.sensor_type),
            interval_seconds=float(data.get("interval_seconds", cls.interval_seconds)),
            mqtt_host=mqtt.get("host", cls.mqtt_host),
            mqtt_port=int(mqtt.get("port", cls.mqtt_port)),
            mqtt_topic=mqtt.get("topic", cls.mqtt_topic),
            mqtt_username=mqtt.get("username", cls.mqtt_username),
            mqtt_password=mqtt.get("password", cls.mqtt_password),
        )
        return cfg._with_env_overrides()

    def _with_env_overrides(self) -> "Config":
        self.sensor_type = os.getenv("SENSOR_TYPE", self.sensor_type)
        self.interval_seconds = float(os.getenv("INTERVAL_SECONDS", self.interval_seconds))
        self.mqtt_host = os.getenv("MQTT_HOST", self.mqtt_host)
        self.mqtt_port = int(os.getenv("MQTT_PORT", self.mqtt_port))
        self.mqtt_topic = os.getenv("MQTT_TOPIC", self.mqtt_topic)
        self.mqtt_username = os.getenv("MQTT_USERNAME", self.mqtt_username)
        self.mqtt_password = os.getenv("MQTT_PASSWORD", self.mqtt_password)
        return self
