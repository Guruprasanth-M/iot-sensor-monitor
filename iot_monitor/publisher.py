"""Publish readings to an MQTT broker (with a broker-free stdout fallback)."""

from __future__ import annotations

import json
from typing import Protocol

from .sensor import Reading


class Publisher(Protocol):
    def publish(self, reading: Reading) -> None: ...

    def close(self) -> None: ...


class StdoutPublisher:
    """Prints readings as JSON lines. Handy for local runs and demos."""

    def __init__(self, topic: str = "sensors/dht22") -> None:
        self._topic = topic

    def publish(self, reading: Reading) -> None:
        print(f"{self._topic} {json.dumps(reading.to_dict())}", flush=True)

    def close(self) -> None:  # nothing to clean up
        pass


class MqttPublisher:
    """Publishes JSON readings to an MQTT broker via ``paho-mqtt``.

    The ``paho`` import is lazy so the package works (and tests run) even when
    the broker client is not installed.
    """

    def __init__(
        self,
        host: str = "localhost",
        port: int = 1883,
        topic: str = "sensors/dht22",
        username: str | None = None,
        password: str | None = None,
        client_id: str = "iot-sensor-monitor",
    ) -> None:
        try:
            import paho.mqtt.client as mqtt  # type: ignore
        except ImportError as exc:
            raise RuntimeError(
                "paho-mqtt not installed. `pip install paho-mqtt` or use the "
                "stdout publisher (MQTT_HOST unset)."
            ) from exc

        self._topic = topic
        self._client = mqtt.Client(client_id=client_id)
        if username:
            self._client.username_pw_set(username, password)
        self._client.connect(host, port, keepalive=60)
        self._client.loop_start()

    def publish(self, reading: Reading) -> None:
        payload = json.dumps(reading.to_dict())
        self._client.publish(self._topic, payload, qos=1)

    def close(self) -> None:
        self._client.loop_stop()
        self._client.disconnect()


def build_publisher(host: str | None, **kwargs) -> Publisher:
    """Return an :class:`MqttPublisher` when ``host`` is set, else stdout."""

    topic = kwargs.get("topic", "sensors/dht22")
    if not host:
        return StdoutPublisher(topic=topic)
    return MqttPublisher(
        host=host,
        port=int(kwargs.get("port", 1883)),
        topic=topic,
        username=kwargs.get("username"),
        password=kwargs.get("password"),
    )
