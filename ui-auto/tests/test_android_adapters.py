"""Android adapter package and legacy import compatibility tests."""

from engine.adapters.android.control import (
    AdbControlDriver as AndroidAdbControlDriver,
    ControlDriver as AndroidControlDriver,
    Ui2ControlDriver as AndroidUi2ControlDriver,
    create_control_driver as android_create_control_driver,
)
from engine.adapters.android.device import AdbDevice as AndroidAdbDevice
from engine.adapters.android.yadb import YadbProvider as AndroidYadbProvider

from engine.control_drivers import (
    AdbControlDriver,
    ControlDriver,
    Ui2ControlDriver,
    create_control_driver,
)
from engine.device import AdbDevice
from engine.yadb import YadbProvider


def test_legacy_modules_reexport_android_implementations():
    assert AdbDevice is AndroidAdbDevice
    assert YadbProvider is AndroidYadbProvider
    assert AdbControlDriver is AndroidAdbControlDriver
    assert Ui2ControlDriver is AndroidUi2ControlDriver
    assert ControlDriver is AndroidControlDriver
    assert create_control_driver is android_create_control_driver
