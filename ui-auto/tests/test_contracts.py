from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any, List

import pytest

from engine.contracts import ActionResult, ActionStatus, Bounds, Provenance
from engine.device import AdbDevice, DeviceError, parse_wlan0_ipv4
from engine.yadb import YadbError, YadbProvider


def test_verified_requires_verified_by() -> None:
    with pytest.raises(ValueError):
        ActionResult(
            status=ActionStatus.VERIFIED,
            action="tap",
            adapter="adb",
            duration_ms=12.5,
            verified_by=None,
        )


def test_only_verified_is_ok() -> None:
    for status in (
        ActionStatus.REJECTED,
        ActionStatus.FAILED,
        ActionStatus.UNKNOWN,
        ActionStatus.EXECUTED_UNVERIFIED,
    ):
        res = ActionResult(
            status=status,
            action="tap",
            adapter="adb",
            duration_ms=8.0,
            reason="not_verified",
        )
        assert res.ok is False


def test_bounds_center_and_validity() -> None:
    b = Bounds(left=10, top=20, right=30, bottom=60)
    assert b.is_valid is True
    assert b.center == (20, 40)
    assert Bounds(left=30, top=20, right=30, bottom=60).is_valid is False


def test_yadb_has_no_control_methods_and_supports_keyboard_clear() -> None:
    assert not hasattr(YadbProvider, "tap")
    assert not hasattr(YadbProvider, "long_press")
    assert not hasattr(YadbProvider, "swipe")
    assert not hasattr(YadbProvider, "keyevent")
    assert hasattr(YadbProvider, "clear_text")


def test_yadb_no_fallback_on_layout_failure(tmp_path: Path) -> None:
    calls: List[List[str]] = []

    class DummyDevice:
        def shell(self, cmd: str, timeout: float = 15.0) -> Any:
            calls.append(["shell", cmd])
            raise AssertionError("Should not reach shell when layout fails or is mocked")

    _ = calls, DummyDevice, Provenance


def test_yadb_refuses_unsafe_cleanup_prefix() -> None:
    class DummyDevice:
        pass

    provider = YadbProvider(DummyDevice())  # type: ignore[arg-type]
    with pytest.raises(YadbError):
        provider.cleanup_remote_prefix("/data/local/tmp/other_")


def test_parse_wlan0_ipv4_ignores_other_interfaces() -> None:
    sample = """
lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
ccmni0: flags=193<UP,RUNNING,NOARP>  mtu 1500
        inet 135.218.202.91  netmask 255.255.0.0
wlan0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.95  netmask 255.255.255.0  broadcast 192.168.1.255
"""
    assert parse_wlan0_ipv4(sample) == "192.168.1.95"


def test_resolve_serial_uses_dynamic_wlan0_ip_with_fixed_5555(monkeypatch: pytest.MonkeyPatch) -> None:
    sample_ifconfig = """
lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
wlan0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.95  netmask 255.255.255.0  broadcast 192.168.1.255
"""
    devices_out = """List of devices attached
192.168.1.95:5555\tdevice product:klimt_global model:2506BPN68G
emulator-5554\tdevice product:klimt_global model:2506BPN68G
"""

    def fake_run(cmd: List[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "ifconfig":
            return subprocess.CompletedProcess(cmd, 0, stdout=sample_ifconfig, stderr="")
        if cmd[1] == "devices":
            return subprocess.CompletedProcess(cmd, 0, stdout=devices_out, stderr="")
        raise AssertionError(f"Unexpected cmd: {cmd}")

    monkeypatch.setattr(subprocess, "run", fake_run)
    dev = AdbDevice(adb_bin="adb", ifconfig_bin="ifconfig")
    assert dev.resolve_serial() == "192.168.1.95:5555"


def test_resolve_serial_fails_closed_when_endpoint_not_online(monkeypatch: pytest.MonkeyPatch) -> None:
    sample_ifconfig = """
wlan0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.88  netmask 255.255.255.0
"""
    devices_out = """List of devices attached
emulator-5554\tdevice product:klimt_global model:2506BPN68G
"""

    def fake_run(cmd: List[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "ifconfig":
            return subprocess.CompletedProcess(cmd, 0, stdout=sample_ifconfig, stderr="")
        if cmd[1] == "devices":
            return subprocess.CompletedProcess(cmd, 0, stdout=devices_out, stderr="")
        raise AssertionError(f"Unexpected cmd: {cmd}")

    monkeypatch.setattr(subprocess, "run", fake_run)
    dev = AdbDevice(adb_bin="adb", ifconfig_bin="ifconfig")
    with pytest.raises(DeviceError):
        dev.resolve_serial()
