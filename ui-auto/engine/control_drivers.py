"""Compatibility exports for the Android ADB control adapter."""

from .adapters.android.control import (
    AdbControlDriver,
    ControlDriver,
    create_control_driver,
)

__all__ = [
    "AdbControlDriver",
    "ControlDriver",
    "create_control_driver",
]
