"""Structural contract tests for the engine Ports."""

from __future__ import annotations

from engine.control_drivers import AdbControlDriver, Ui2ControlDriver
from engine.device import AdbDevice
from engine.ports import ControlPort, DevicePort, ObservationPort, TextInputPort
from engine.yadb import YadbProvider


def test_android_adapters_satisfy_device_and_observation_ports() -> None:
    device = AdbDevice(serial="fake:5555")
    yadb = YadbProvider(device)

    assert isinstance(device, DevicePort)
    assert isinstance(yadb, ObservationPort)
    assert isinstance(yadb, TextInputPort)


def test_android_control_drivers_satisfy_control_port() -> None:
    device = AdbDevice(serial="fake:5555")
    adb_driver = AdbControlDriver(device)
    ui2_driver = Ui2ControlDriver(device, connector=lambda _serial: object())

    assert isinstance(adb_driver, ControlPort)
    assert isinstance(ui2_driver, ControlPort)
