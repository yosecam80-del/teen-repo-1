"""Control drivers (UI2 & raw ADB input) strictly restricted to coordinate/key dispatch.

Observation methods (dump_hierarchy, screenshot, xpath, UI selectors) are
explicitly forbidden in this module. No silent fallback between UI2 and ADB.
"""

from __future__ import annotations

import shlex
import time
from typing import Any, Callable, Optional, Protocol

from ...contracts import CommandResult, ControlDriverType
from ...ports import DevicePort


class ControlDriver(Protocol):
    name: str

    def tap(self, x: int, y: int, timeout: float = 10.0) -> CommandResult: ...
    def long_press(self, x: int, y: int, duration_ms: int = 600, timeout: float = 15.0) -> CommandResult: ...
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300, timeout: float = 15.0) -> CommandResult: ...
    def keyevent(self, key: str, timeout: float = 10.0) -> CommandResult: ...


class AdbControlDriver:
    """Raw ADB input driver (`adb shell input ...`)."""

    name = ControlDriverType.ADB.value

    def __init__(self, device: DevicePort) -> None:
        self.device = device

    def tap(self, x: int, y: int, timeout: float = 10.0) -> CommandResult:
        return self.device.shell(f"input tap {int(x)} {int(y)}", timeout=timeout)

    def long_press(self, x: int, y: int, duration_ms: int = 600, timeout: float = 15.0) -> CommandResult:
        ix, iy, dur = int(x), int(y), int(duration_ms)
        return self.device.shell(f"input swipe {ix} {iy} {ix} {iy} {dur}", timeout=timeout)

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300, timeout: float = 15.0) -> CommandResult:
        return self.device.shell(
            f"input swipe {int(x1)} {int(y1)} {int(x2)} {int(y2)} {int(duration_ms)}",
            timeout=timeout,
        )

    def keyevent(self, key: str, timeout: float = 10.0) -> CommandResult:
        return self.device.shell(f"input keyevent {shlex.quote(str(key))}", timeout=timeout)


class Ui2ControlDriver:
    """uiautomator2 coordinate/key control driver (strictly no UI observation)."""

    name = ControlDriverType.UI2.value

    def __init__(
        self,
        device: DevicePort,
        connector: Optional[Callable[[str], Any]] = None,
    ) -> None:
        self.device = device
        self._connector = connector
        self._client: Any = None

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client
        serial = self.device.resolve_serial()
        if self._connector is not None:
            self._client = self._connector(serial)
            return self._client
        import uiautomator2 as u2

        self._client = u2.connect(serial)
        return self._client

    def _exec(self, label: str, fn: Callable[[Any], None]) -> CommandResult:
        t0 = time.monotonic()
        try:
            client = self._get_client()
            fn(client)
            dt = (time.monotonic() - t0) * 1000.0
            return CommandResult(cmd=("ui2", label), returncode=0, stdout="ok", stderr="", duration_ms=dt)
        except Exception as exc:  # noqa: BLE001
            dt = (time.monotonic() - t0) * 1000.0
            return CommandResult(cmd=("ui2", label), returncode=1, stdout="", stderr=str(exc), duration_ms=dt)

    def tap(self, x: int, y: int, timeout: float = 10.0) -> CommandResult:
        _ = timeout
        return self._exec(f"click({x},{y})", lambda d: d.click(int(x), int(y)))

    def long_press(self, x: int, y: int, duration_ms: int = 600, timeout: float = 15.0) -> CommandResult:
        _ = timeout
        sec = max(0.05, float(duration_ms) / 1000.0)
        return self._exec(f"long_click({x},{y},{sec:.2f}s)", lambda d: d.long_click(int(x), int(y), duration=sec))

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300, timeout: float = 15.0) -> CommandResult:
        _ = timeout
        sec = max(0.05, float(duration_ms) / 1000.0)
        return self._exec(
            f"swipe({x1},{y1},{x2},{y2},{sec:.2f}s)",
            lambda d: d.swipe(int(x1), int(y1), int(x2), int(y2), duration=sec),
        )

    def keyevent(self, key: str, timeout: float = 10.0) -> CommandResult:
        _ = timeout
        norm = str(key).strip().lower()
        if norm.startswith("keycode_"):
            norm = norm[len("keycode_") :]
        return self._exec(f"press({norm})", lambda d: d.press(norm))


def create_control_driver(driver_type: ControlDriverType, device: DevicePort) -> ControlDriver:
    if driver_type == ControlDriverType.ADB:
        return AdbControlDriver(device)
    if driver_type == ControlDriverType.UI2:
        return Ui2ControlDriver(device)
    raise ValueError(f"Unsupported control driver: {driver_type}")
