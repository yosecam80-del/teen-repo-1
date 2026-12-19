"""Pipeline tests: XML parsing, ambiguity rejection, UI2/ADB routing, Verification gate."""

from __future__ import annotations

from pathlib import Path

from engine.actions import ActionEngine
from engine.contracts import ActionStatus, BranchStatus, CommandResult, Snapshot
from engine.control_drivers import AdbControlDriver, Ui2ControlDriver
from engine.device import AdbDevice
from engine.perception import parse_yadb_xml
from engine.reasoning import Selector, select_target
from engine.verification import verify_snapshot_changed
from engine.yadb import YadbProvider


SAMPLE_XML = """<?xml version='1.0' encoding='UTF-8'?>
<hierarchy rotation="0">
  <node index="0" text="OK" resource-id="com.app:id/btn_ok" class="android.widget.Button"
        content-desc="" clickable="true" enabled="true" scrollable="false" bounds="[10,20][110,80]" />
  <node index="1" text="OK" resource-id="com.app:id/btn_ok_2" class="android.widget.Button"
        content-desc="" clickable="true" enabled="true" scrollable="false" bounds="[120,20][220,80]" />
  <node index="2" text="Hủy bỏ" resource-id="com.app:id/btn_cancel" class="android.widget.Button"
        content-desc="" clickable="true" enabled="false" scrollable="false" bounds="[10,100][110,160]" />
</hierarchy>
"""


def test_parse_xml_and_ambiguity_rejection(tmp_path: Path) -> None:
    xml_file = tmp_path / "layout.xml"
    xml_file.write_text(SAMPLE_XML, encoding="utf-8")
    nodes = parse_yadb_xml(str(xml_file), snapshot_id="snap-1")
    assert len(nodes) == 3

    res_amb = select_target(nodes, Selector(text="OK", exact=True))
    assert res_amb.ambiguous is True
    assert res_amb.selected is None

    res_ok = select_target(nodes, Selector(text="OK", exact=True, resource_id="com.app:id/btn_ok"))
    assert res_ok.ambiguous is False
    assert res_ok.selected is not None
    assert res_ok.selected.node.bounds.center == (60, 50)

    res_dis = select_target(nodes, Selector(text="Huy bo", require_enabled=True))
    assert res_dis.selected is None


def test_adb_control_driver_routing_and_verification_gate() -> None:
    shell_calls = []

    class RecordingDevice(AdbDevice):
        def shell(self, shell_cmd: str, timeout: float = 15.0) -> CommandResult:
            shell_calls.append(shell_cmd)
            return CommandResult(("adb", "shell", shell_cmd), 0, "ok", "", 8.0)

    dev = RecordingDevice(serial="fake:5555")
    engine = ActionEngine(YadbProvider(dev), AdbControlDriver(dev))

    act = engine.tap(60, 50, screen_width=1080, screen_height=2400)
    assert act.status == ActionStatus.EXECUTED_UNVERIFIED
    assert act.adapter == "adb"
    assert act.ok is False
    assert shell_calls[-1] == "input tap 60 50"

    # Type phai di qua YADB (-keyboardClear + -keyboard), khong dung input text
    t_act = engine.input_text("Xin chào", clear_first=True)
    assert t_act.status == ActionStatus.EXECUTED_UNVERIFIED
    assert t_act.adapter == "yadb"
    assert "-keyboardClear" in shell_calls[-2]
    assert "-keyboard" in shell_calls[-1]

    before = Snapshot("s1", 1000, "fake:5555", 1080, 2400, 0, BranchStatus.OK, BranchStatus.SKIPPED, xml_sha256="aaa")
    after_same = Snapshot("s2", 1500, "fake:5555", 1080, 2400, 0, BranchStatus.OK, BranchStatus.SKIPPED, xml_sha256="aaa")
    after_diff = Snapshot("s3", 1500, "fake:5555", 1080, 2400, 0, BranchStatus.OK, BranchStatus.SKIPPED, xml_sha256="bbb")

    assert verify_snapshot_changed(act, before, after_same).status == ActionStatus.FAILED
    res_diff = verify_snapshot_changed(act, before, after_diff)
    assert res_diff.status == ActionStatus.VERIFIED
    assert res_diff.ok is True
    assert res_diff.verified_by == "yadb_snapshot_diff"


def test_ui2_control_driver_coordinate_only_and_no_fallback() -> None:
    events = []

    class FakeUi2Client:
        def click(self, x: int, y: int) -> None:
            events.append(("click", x, y))

        def swipe(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.3) -> None:
            raise RuntimeError("ui2 swipe error")

        def press(self, key: str) -> None:
            events.append(("press", key))

    adb_shell_calls = []

    class GuardDevice(AdbDevice):
        def shell(self, shell_cmd: str, timeout: float = 15.0) -> CommandResult:
            adb_shell_calls.append(shell_cmd)
            return CommandResult(("adb", "shell", shell_cmd), 0, "", "", 1.0)

    dev = GuardDevice(serial="fake:5555")
    ui2_driver = Ui2ControlDriver(dev, connector=lambda _s: FakeUi2Client())
    engine = ActionEngine(YadbProvider(dev), ui2_driver)

    r_tap = engine.tap(100, 200)
    assert r_tap.status == ActionStatus.EXECUTED_UNVERIFIED
    assert r_tap.adapter == "ui2"
    assert events[-1] == ("click", 100, 200)

    r_key = engine.keyevent("KEYCODE_BACK")
    assert r_key.status == ActionStatus.EXECUTED_UNVERIFIED
    assert events[-1] == ("press", "back")

    # UI2 loi phai tra FAILED, tuyet doi khong fallback sang adb shell input
    r_swipe = engine.swipe(10, 20, 30, 40)
    assert r_swipe.status == ActionStatus.FAILED
    assert r_swipe.adapter == "ui2"
    assert adb_shell_calls == []
