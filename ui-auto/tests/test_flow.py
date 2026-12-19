"""Tests for selector postconditions, wait_until, flow schema validation, and bounded retry."""

from __future__ import annotations

import pytest

from engine.contracts import ActionResult, ActionStatus, Bounds, BranchStatus, Node, Provenance, Snapshot
from engine.flow import FlowError, run_flow, validate_flow_schema
from engine.observation import ObservationManager
from engine.reasoning import Selector
from engine.verification import verify_selector_state, wait_until


def test_verify_selector_state_present_and_absent() -> None:
    act = ActionResult(ActionStatus.EXECUTED_UNVERIFIED, "tap", "adb", 10.0, exit_code=0)
    snap = Snapshot("s1", 1000, "fake:5555", 1080, 2400, 0, BranchStatus.OK, BranchStatus.SKIPPED, xml_sha256="x1")
    nodes = [Node("t1", Provenance.YADB_TREE, Bounds(0, 0, 100, 50), text="Xong")]

    ok_present = verify_selector_state(act, snap, nodes, Selector(text="Xong", exact=True), expect_present=True)
    assert ok_present.status == ActionStatus.VERIFIED
    assert ok_present.verified_by == "yadb_selector_postcondition"

    fail_absent = verify_selector_state(act, snap, nodes, Selector(text="Xong", exact=True), expect_present=False)
    assert fail_absent.status == ActionStatus.FAILED


def test_wait_until_timeout_and_success() -> None:
    calls = {"n": 0}
    clock = {"t": 0.0}

    class FakeObs(ObservationManager):
        def __init__(self) -> None:
            pass

        def capture(self, include_xml: bool = True, include_screenshot: bool = False, timeout: float = 15.0) -> Snapshot:
            calls["n"] += 1
            return Snapshot(f"s{calls['n']}", 1000, "fake:5555", 1080, 2400, 0, BranchStatus.OK, BranchStatus.SKIPPED)

        def cleanup_snapshot(self, snapshot: Snapshot) -> None:
            return None

    def advance_clock(dt: float) -> None:
        clock["t"] += dt

    res_fail = wait_until(
        obs=FakeObs(),
        perceive_fn=lambda _s: [],
        selector=Selector(text="Không có"),
        expect_present=True,
        timeout_sec=1.0,
        poll_sec=0.5,
        clock_fn=lambda: clock["t"],
        sleep_fn=advance_clock,
    )
    assert res_fail.status == ActionStatus.FAILED
    assert res_fail.reason.startswith("wait_timeout")

    res_ok = wait_until(
        obs=FakeObs(),
        perceive_fn=lambda _s: [Node("t1", Provenance.YADB_TREE, Bounds(0, 0, 50, 50), text="Sẵn sàng")],
        selector=Selector(text="Sẵn sàng", exact=True),
        expect_present=True,
        timeout_sec=2.0,
        poll_sec=0.5,
        clock_fn=lambda: clock["t"],
        sleep_fn=advance_clock,
    )
    assert res_ok.status == ActionStatus.VERIFIED


def test_flow_schema_validation_and_bounded_retry() -> None:
    with pytest.raises(FlowError):
        validate_flow_schema({"steps": [{"action": "tap", "selector": {}}]})

    with pytest.raises(FlowError):
        validate_flow_schema({"steps": [{"action": "keyevent", "key": "BACK", "max_retries": 99}]})

    attempts = {"tap": 0}

    class FakeRuntime:
        def tap_selector(self, selector: Selector, enable_ocr: bool = False, max_scrolls: int = 0, scroll_dir: str = "down", settle_sec: float = 0.4) -> ActionResult:
            attempts["tap"] += 1
            if attempts["tap"] < 2:
                return ActionResult(ActionStatus.FAILED, "tap", "adb", 5.0, reason="postcondition_no_ui_change")
            return ActionResult(ActionStatus.VERIFIED, "tap", "adb", 5.0, reason="postcondition_ui_changed", verified_by="yadb_snapshot_diff")

        def type_text(self, text: str, clear_first: bool = False, settle_sec: float = 0.4) -> ActionResult:
            return ActionResult(ActionStatus.VERIFIED, "type", "yadb", 5.0, verified_by="yadb_snapshot_diff")

        def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300, settle_sec: float = 0.4) -> ActionResult:
            return ActionResult(ActionStatus.VERIFIED, "swipe", "adb", 5.0, verified_by="yadb_snapshot_diff")

        def long_press(self, x: int, y: int, duration_ms: int = 600, settle_sec: float = 0.4) -> ActionResult:
            return ActionResult(ActionStatus.VERIFIED, "long_press", "adb", 5.0, verified_by="yadb_snapshot_diff")

        def keyevent(self, key: str, settle_sec: float = 0.4) -> ActionResult:
            return ActionResult(ActionStatus.VERIFIED, "keyevent", "adb", 5.0, verified_by="yadb_snapshot_diff")

        def wait_for(self, selector: Selector, expect_present: bool = True, timeout_sec: float = 5.0, poll_sec: float = 0.4) -> ActionResult:
            return ActionResult(ActionStatus.VERIFIED, "wait", "yadb", 5.0, verified_by="yadb_wait_poll")

    flow = {
        "name": "retry-once",
        "steps": [
            {"action": "tap", "selector": {"text": "Lưu", "exact": True}, "max_retries": 2},
        ],
    }
    out = run_flow(FakeRuntime(), flow)
    assert out["ok"] is True
    assert out["steps"][0]["attempts"] == 2
