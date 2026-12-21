"""Android composition root for the platform-neutral ui-auto Runtime."""

from __future__ import annotations

from typing import Any, Dict, Optional

from ...runtime import UiAutoRuntime
from .control import create_control_driver
from .device import AdbDevice, DeviceError
from .yadb import YadbProvider


def create_android_runtime(
    serial: Optional[str] = None,
) -> UiAutoRuntime:
    """Compose the YADB and ADB capabilities into Runtime."""
    device = AdbDevice(serial=serial)
    yadb = YadbProvider(device)
    control_driver = create_control_driver(device)

    def diagnostics() -> Dict[str, Any]:
        try:
            resolved_serial = device.resolve_serial()
        except DeviceError as exc:
            return {
                "ok": False,
                "stage": "adb_device",
                "driver": "adb",
                "error": str(exc),
            }

        pre = yadb.preflight()
        return {
            "ok": pre.ok,
            "serial": resolved_serial,
            "driver": "adb",
            "yadb_bin": yadb.remote_bin,
            "yadb_exit_code": pre.returncode,
            "yadb_info": pre.stdout.strip(),
            "yadb_error": pre.stderr.strip(),
        }

    return UiAutoRuntime(
        observation=yadb,
        text_input=yadb,
        control_driver=control_driver,
        diagnostics=diagnostics,
    )
