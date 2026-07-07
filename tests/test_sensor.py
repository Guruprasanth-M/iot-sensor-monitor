"""Tests for the sensor layer — all run against the simulator, no hardware."""

from iot_monitor.sensor import Reading, SimulatedSensor, build_sensor


def test_simulated_reading_is_in_plausible_range():
    sensor = SimulatedSensor()
    reading = sensor.read()
    assert isinstance(reading, Reading)
    assert 0.0 <= reading.humidity_pct <= 100.0
    assert 10.0 <= reading.temperature_c <= 40.0
    assert reading.timestamp > 0


def test_reading_to_dict_rounds_values():
    reading = Reading(temperature_c=24.12345, humidity_pct=55.6789, timestamp=1.0)
    data = reading.to_dict()
    assert data == {"temperature_c": 24.12, "humidity_pct": 55.68, "timestamp": 1.0}


def test_build_sensor_returns_simulator_for_sim_aliases():
    for alias in ("sim", "simulated", "FAKE"):
        assert isinstance(build_sensor(alias), SimulatedSensor)


def test_build_sensor_rejects_unknown_type():
    import pytest

    with pytest.raises(ValueError):
        build_sensor("thermonuclear")
