"""Tests for config loading and the stdout publisher fallback."""

import json

from iot_monitor.config import Config
from iot_monitor.publisher import StdoutPublisher, build_publisher
from iot_monitor.sensor import Reading


def test_config_defaults_when_no_file():
    cfg = Config.load(path=None)
    assert cfg.sensor_type == "sim"
    assert cfg.mqtt_host == ""
    assert cfg.interval_seconds == 5.0


def test_config_reads_file(tmp_path):
    path = tmp_path / "config.json"
    path.write_text(json.dumps({
        "sensor_type": "dht22",
        "interval_seconds": 10,
        "mqtt": {"host": "broker.local", "port": 8883, "topic": "t/x"},
    }))
    cfg = Config.load(path=path)
    assert cfg.sensor_type == "dht22"
    assert cfg.interval_seconds == 10.0
    assert cfg.mqtt_host == "broker.local"
    assert cfg.mqtt_port == 8883
    assert cfg.mqtt_topic == "t/x"


def test_env_overrides_win(monkeypatch):
    monkeypatch.setenv("SENSOR_TYPE", "sim")
    monkeypatch.setenv("MQTT_HOST", "env-broker")
    cfg = Config.load(path=None)
    assert cfg.sensor_type == "sim"
    assert cfg.mqtt_host == "env-broker"


def test_build_publisher_without_host_is_stdout():
    pub = build_publisher(host="")
    assert isinstance(pub, StdoutPublisher)


def test_stdout_publisher_emits_topic_and_json(capsys):
    pub = build_publisher(host="", topic="sensors/test")
    pub.publish(Reading(temperature_c=20.0, humidity_pct=50.0, timestamp=1.0))
    pub.close()
    out = capsys.readouterr().out.strip()
    assert out.startswith("sensors/test ")
    payload = json.loads(out.split(" ", 1)[1])
    assert payload["temperature_c"] == 20.0
    assert payload["humidity_pct"] == 50.0
