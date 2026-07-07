"""Sensor abstraction: a real DHT22 reader and a hardware-free simulator.

The simulator lets the whole pipeline run and be tested on any machine, while
the real reader is used on a Raspberry Pi / ESP-class board with a DHT22 wired
to a GPIO pin.
"""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Reading:
    """A single sensor reading."""

    temperature_c: float
    humidity_pct: float
    timestamp: float

    def to_dict(self) -> dict:
        return {
            "temperature_c": round(self.temperature_c, 2),
            "humidity_pct": round(self.humidity_pct, 2),
            "timestamp": self.timestamp,
        }


class Sensor(Protocol):
    """Anything that can produce a :class:`Reading`."""

    def read(self) -> Reading: ...


class SimulatedSensor:
    """Produces plausible temperature/humidity values without any hardware.

    Temperature follows a slow sine wave around ``base_temp_c`` so a stream of
    readings looks like a real environment rather than pure noise.
    """

    def __init__(self, base_temp_c: float = 24.0, base_humidity_pct: float = 55.0) -> None:
        self._base_temp = base_temp_c
        self._base_humidity = base_humidity_pct
        self._t0 = time.time()

    def read(self) -> Reading:
        elapsed = time.time() - self._t0
        # Slow ~2 minute cycle plus a little jitter.
        temp = self._base_temp + 3.0 * math.sin(elapsed / 20.0) + random.uniform(-0.3, 0.3)
        humidity = self._base_humidity - 5.0 * math.sin(elapsed / 25.0) + random.uniform(-1.0, 1.0)
        humidity = max(0.0, min(100.0, humidity))
        return Reading(temperature_c=temp, humidity_pct=humidity, timestamp=time.time())


class Dht22Sensor:
    """Reads a real DHT22 sensor via the ``adafruit_dht`` library.

    Imports are done lazily so the package still installs and the simulator
    still works on machines without the hardware libraries present.
    """

    def __init__(self, pin: str = "D4") -> None:
        try:
            import adafruit_dht  # type: ignore
            import board  # type: ignore
        except ImportError as exc:  # pragma: no cover - hardware only
            raise RuntimeError(
                "adafruit_dht/board not installed. Install the hardware extras "
                "or use SENSOR_TYPE=sim."
            ) from exc

        self._device = adafruit_dht.DHT22(getattr(board, pin))

    def read(self) -> Reading:  # pragma: no cover - hardware only
        temperature = self._device.temperature
        humidity = self._device.humidity
        if temperature is None or humidity is None:
            raise RuntimeError("DHT22 returned no data; retry on the next tick")
        return Reading(temperature_c=temperature, humidity_pct=humidity, timestamp=time.time())


def build_sensor(sensor_type: str, **kwargs) -> Sensor:
    """Factory: ``"sim"`` → :class:`SimulatedSensor`, ``"dht22"`` → :class:`Dht22Sensor`."""

    sensor_type = sensor_type.lower()
    if sensor_type in ("sim", "simulated", "fake"):
        return SimulatedSensor()
    if sensor_type in ("dht22", "dht", "real"):
        return Dht22Sensor(pin=kwargs.get("pin", "D4"))
    raise ValueError(f"Unknown sensor type: {sensor_type!r}")
