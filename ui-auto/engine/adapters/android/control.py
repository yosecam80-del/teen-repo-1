"""ADB control adapter restricted to coordinate/key dispatch.

Observation methods belong to the YADB observation adapter.
No silent fallback or alternate control backend is permitted.
"""

from __future__ import annotations

import shlex
from typing import Protocol

from ...contracts import CommandResult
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


def create_control_driver(device: DevicePort) -> ControlDriver:
    """Create the sole supported Android control adapter."""
    return AdbControlDriver(device)
