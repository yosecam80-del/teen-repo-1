"""Android composition root for the platform-neutral ui-auto Runtime."""

from __future__ import annotations

import importlib.metadata
import importlib.util
from typing import Any, Dict, Optional

from ...contracts import ControlDriverType
from ...runtime import UiAutoRuntime
from .control import create_control_driver
from .device import AdbDevice, DeviceError
from .yadb import YadbProvider


def create_android_runtime(
    serial: Optional[str] = None,
    driver: str = ControlDriverType.ADB.value,
) -> UiAutoRuntime:
    """Compose Android adapters and inject their capabilities into Runtime."""
    driver_type = ControlDriverType(driver)
    device = AdbDevice(serial=serial)
    yadb = YadbProvider(device)
    control_driver = create_control_driver(driver_type, device)

    def diagnostics() -> Dict[str, Any]:
        ui2_spec = importlib.util.find_spec("uiautomator2")
        ui2_ver: Optional[str] = None

        if ui2_spec is not None:
            try:
                ui2_ver = importlib.metadata.version("uiautomator2")
            except Exception:  # noqa: BLE001
                ui2_ver = "unknown"

        try:
            resolved_serial = device.resolve_serial()
        except DeviceError as exc:
            return {
                "ok": False,
                "stage": "adb_device",
                "driver": driver_type.value,
                "uiautomator2_available": ui2_spec is not None,
                "uiautomator2_version": ui2_ver,
                "error": str(exc),
            }

        pre = yadb.preflight()
        ok = pre.ok and (
            driver_type != ControlDriverType.UI2 or ui2_spec is not None
        )

        return {
            "ok": ok,
            "serial": resolved_serial,
            "driver": driver_type.value,
            "yadb_bin": yadb.remote_bin,
            "yadb_exit_code": pre.returncode,
            "yadb_info": pre.stdout.strip(),
            "yadb_error": pre.stderr.strip(),
            "uiautomator2_available": ui2_spec is not None,
            "uiautomator2_version": ui2_ver,
        }

    return UiAutoRuntime(
        observation=yadb,
        text_input=yadb,
        control_driver=control_driver,
        diagnostics=diagnostics,
    )
