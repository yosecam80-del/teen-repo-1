"""Pipeline tests: XML parsing, ambiguity rejection, ADB routing and Verification gate."""

from __future__ import annotations

from pathlib import Path

from engine.actions import ActionEngine
from engine.contracts import ActionStatus, Bounds, BranchStatus, CommandResult, Node, Provenance, Snapshot
from engine.control_drivers import AdbControlDriver
from engine.device import AdbDevice
from engine.perception import parse_yadb_xml
from engine.reasoning import Selector, normalize_text, select_target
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


def test_normalize_text_removes_vietnamese_d_stroke() -> None:
    assert normalize_text("Đăng nhập") == "dang nhap"
    assert normalize_text("đĂNG NHẬP") == "dang nhap"
    assert normalize_text("  Đăng   nhập  ") == "dang nhap"


def test_select_target_matches_vietnamese_d_stroke_without_exact_mode() -> None:
    node = Node(
        node_id="login",
        provenance=Provenance.YADB_TREE,
        bounds=Bounds(10, 20, 110, 80),
        text="Đăng nhập",
        clickable=True,
        enabled=True,
        confidence=1.0,
    )

    result = select_target([node], Selector(text="dang nhap"))

    assert result.ambiguous is False
    assert result.selected is not None
    assert result.selected.node.node_id == "login"


def test_select_target_exact_text_remains_accent_sensitive() -> None:
    node = Node(
        node_id="login",
        provenance=Provenance.YADB_TREE,
        bounds=Bounds(10, 20, 110, 80),
        text="Đăng nhập",
        clickable=True,
        enabled=True,
        confidence=1.0,
    )

    result = select_target([node], Selector(text="dang nhap", exact=True))

    assert result.selected is None
    assert result.reason == "no_match"
