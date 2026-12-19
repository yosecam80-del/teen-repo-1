"""Runtime orchestrator: YADB observation/input + explicit UI2/ADB control + Verification + Flow."""

from __future__ import annotations

import importlib.metadata
import importlib.util
import time
from typing import Any, Callable, Dict, List, Optional

from .actions import ActionEngine
from .contracts import ActionResult, ActionStatus, ControlDriverType, Node, Snapshot
from .control_drivers import create_control_driver
from .device import AdbDevice, DeviceError
from .flow import load_and_validate_flow, run_flow
from .fusion import fuse_nodes
from .navigation import find_with_scroll
from .observation import ObservationManager
from .perception import perceive_snapshot
from .reasoning import Selector, is_snapshot_stale, select_target
from .verification import verify_snapshot_changed, wait_until
from .yadb import YadbProvider


class UiAutoRuntime:
    def __init__(
        self,
        serial: Optional[str] = None,
        driver: str = ControlDriverType.ADB.value,
    ) -> None:
        self.driver_type = ControlDriverType(driver)
        self.device = AdbDevice(serial=serial)
        self.yadb = YadbProvider(self.device)
        self.control_driver = create_control_driver(self.driver_type, self.device)
        self.obs = ObservationManager(self.yadb)
        self.actions = ActionEngine(self.yadb, self.control_driver)

    def _perceive(self, snap: Snapshot, enable_ocr: bool = False) -> List[Node]:
        raw = perceive_snapshot(snap, enable_ocr=enable_ocr)
        return fuse_nodes(raw)

    def doctor(self) -> Dict[str, Any]:
        ui2_spec = importlib.util.find_spec("uiautomator2")
        ui2_ver: Optional[str] = None
        if ui2_spec is not None:
            try:
                ui2_ver = importlib.metadata.version("uiautomator2")
            except Exception:  # noqa: BLE001
                ui2_ver = "unknown"
        try:
            serial = self.device.resolve_serial()
        except DeviceError as exc:
            return {
                "ok": False,
                "stage": "adb_device",
                "driver": self.driver_type.value,
                "uiautomator2_available": ui2_spec is not None,
                "uiautomator2_version": ui2_ver,
                "error": str(exc),
            }
        pre = self.yadb.preflight()
        ok = pre.ok and (self.driver_type != ControlDriverType.UI2 or ui2_spec is not None)
        return {
            "ok": ok,
            "serial": serial,
            "driver": self.driver_type.value,
            "yadb_bin": self.yadb.remote_bin,
            "yadb_exit_code": pre.returncode,
            "yadb_info": pre.stdout.strip(),
            "yadb_error": pre.stderr.strip(),
            "uiautomator2_available": ui2_spec is not None,
            "uiautomator2_version": ui2_ver,
        }

    def scan(self, enable_ocr: bool = False, keep_tmp: bool = False) -> Dict[str, Any]:
        snap = self.obs.capture(include_xml=True, include_screenshot=enable_ocr)
        try:
            nodes = self._perceive(snap, enable_ocr=enable_ocr)
            return {
                "ok": snap.is_usable,
                "snapshot_id": snap.snapshot_id,
                "serial": snap.serial,
                "xml_status": snap.xml_status.value,
                "screenshot_status": snap.screenshot_status.value,
                "node_count": len(nodes),
                "errors": snap.errors,
                "nodes": [
                    {
                        "node_id": n.node_id,
                        "provenance": n.provenance.value,
                        "text": n.text,
                        "content_desc": n.content_desc,
                        "resource_id": n.resource_id,
                        "clickable": n.clickable,
                        "enabled": n.enabled,
                        "bounds": [n.bounds.left, n.bounds.top, n.bounds.right, n.bounds.bottom],
                    }
                    for n in nodes[:100]
                ],
            }
        finally:
            if not keep_tmp:
                self.obs.cleanup_snapshot(snap)

    def find(
        self,
        selector: Selector,
        enable_ocr: bool = False,
        max_scrolls: int = 0,
        scroll_dir: str = "down",
    ) -> Dict[str, Any]:
        if max_scrolls > 0:
            outcome = find_with_scroll(
                obs=self.obs,
                perceive_fn=lambda s: self._perceive(s, enable_ocr=enable_ocr),
                actions=self.actions,
                selector=selector,
                max_scrolls=max_scrolls,
                direction=scroll_dir,
            )
            sel = outcome.selection
            return {
                "ok": outcome.found and sel is not None and sel.selected is not None,
                "ambiguous": sel.ambiguous if sel else False,
                "reason": outcome.stop_reason,
                "scrolls_performed": outcome.scrolls_performed,
                "candidate_count": len(sel.candidates) if sel else 0,
                "selected": (
                    {
                        "node_id": sel.selected.node.node_id,
                        "provenance": sel.selected.provenance.value,
                        "score": sel.selected.score,
                        "text": sel.selected.node.text,
                        "center": list(sel.selected.node.bounds.center),
                        "clickable": sel.selected.node.clickable,
                        "enabled": sel.selected.node.enabled,
                    }
                    if (sel and sel.selected)
                    else None
                ),
            }

        snap = self.obs.capture(include_xml=True, include_screenshot=enable_ocr)
        try:
            if not snap.is_usable:
                return {"ok": False, "status": ActionStatus.FAILED.value, "reason": "snapshot_unusable", "errors": snap.errors}
            nodes = self._perceive(snap, enable_ocr=enable_ocr)
            sel = select_target(nodes, selector)
            return {
                "ok": sel.selected is not None,
                "snapshot_id": snap.snapshot_id,
                "ambiguous": sel.ambiguous,
                "reason": sel.reason,
                "scrolls_performed": 0,
                "candidate_count": len(sel.candidates),
                "selected": (
                    {
                        "node_id": sel.selected.node.node_id,
                        "provenance": sel.selected.provenance.value,
                        "score": sel.selected.score,
                        "text": sel.selected.node.text,
                        "center": list(sel.selected.node.bounds.center),
                        "clickable": sel.selected.node.clickable,
                        "enabled": sel.selected.node.enabled,
                    }
                    if sel.selected
                    else None
                ),
            }
        finally:
            self.obs.cleanup_snapshot(snap)

    def _run_verified(
        self,
        action_name: str,
        adapter_name: str,
        dispatch_fn: Callable[[], ActionResult],
        include_screenshot: bool = False,
        settle_sec: float = 0.4,
    ) -> ActionResult:
        before = self.obs.capture(include_xml=True, include_screenshot=include_screenshot)
        after = None
        try:
            if not before.is_usable:
                return ActionResult(
                    status=ActionStatus.FAILED,
                    action=action_name,
                    adapter=adapter_name,
                    duration_ms=0.0,
                    reason="before_snapshot_unusable",
                    evidence={"errors": before.errors},
                )
            act = dispatch_fn()
            if act.status != ActionStatus.EXECUTED_UNVERIFIED:
                return act
            time.sleep(settle_sec)
            after = self.obs.capture(include_xml=True, include_screenshot=include_screenshot)
            return verify_snapshot_changed(act, before, after)
        finally:
            self.obs.cleanup_snapshot(before)
            if after is not None:
                self.obs.cleanup_snapshot(after)

    def tap_selector(
        self,
        selector: Selector,
        enable_ocr: bool = False,
        max_scrolls: int = 0,
        scroll_dir: str = "down",
        settle_sec: float = 0.4,
    ) -> ActionResult:
        if max_scrolls > 0:
            outcome = find_with_scroll(
                obs=self.obs,
                perceive_fn=lambda s: self._perceive(s, enable_ocr=enable_ocr),
                actions=self.actions,
                selector=selector,
                max_scrolls=max_scrolls,
                direction=scroll_dir,
            )
            sel = outcome.selection
            if sel and sel.ambiguous:
                return ActionResult(
                    status=ActionStatus.REJECTED,
                    action="tap",
                    adapter=self.control_driver.name,
                    duration_ms=0.0,
                    reason=sel.reason,
                    evidence={"scrolls_performed": outcome.scrolls_performed},
                )
            if not outcome.found or not sel or not sel.selected:
                return ActionResult(
                    status=ActionStatus.FAILED,
                    action="tap",
                    adapter=self.control_driver.name,
                    duration_ms=0.0,
                    reason=outcome.stop_reason,
                    evidence={"scrolls_performed": outcome.scrolls_performed},
                )
            cx, cy = sel.selected.node.bounds.center
            return self._run_verified(
                action_name="tap",
                adapter_name=self.control_driver.name,
                dispatch_fn=lambda: self.actions.tap(cx, cy),
                include_screenshot=enable_ocr,
                settle_sec=settle_sec,
            )

        before = self.obs.capture(include_xml=True, include_screenshot=enable_ocr)
        after = None
        try:
            if not before.is_usable:
                return ActionResult(
                    status=ActionStatus.FAILED,
                    action="tap",
                    adapter=self.control_driver.name,
                    duration_ms=0.0,
                    reason="before_snapshot_unusable",
                    evidence={"errors": before.errors},
                )
            if is_snapshot_stale(before):
                return ActionResult(
                    status=ActionStatus.REJECTED,
                    action="tap",
                    adapter=self.control_driver.name,
                    duration_ms=0.0,
                    reason="snapshot_stale",
                )
            nodes = self._perceive(before, enable_ocr=enable_ocr)
            sel = select_target(nodes, selector)
            if sel.ambiguous:
                return ActionResult(
                    status=ActionStatus.REJECTED,
                    action="tap",
                    adapter=self.control_driver.name,
                    duration_ms=0.0,
                    reason=sel.reason,
                    evidence={"candidate_count": len(sel.candidates)},
                )
            if sel.selected is None:
                return ActionResult(
                    status=ActionStatus.FAILED,
                    action="tap",
                    adapter=self.control_driver.name,
                    duration_ms=0.0,
                    reason=sel.reason,
                )
            cx, cy = sel.selected.node.bounds.center
            act = self.actions.tap(cx, cy, before.screen_width, before.screen_height)
            if act.status != ActionStatus.EXECUTED_UNVERIFIED:
                return act
            time.sleep(settle_sec)
            after = self.obs.capture(include_xml=True, include_screenshot=enable_ocr)
            return verify_snapshot_changed(act, before, after)
        finally:
            self.obs.cleanup_snapshot(before)
            if after is not None:
                self.obs.cleanup_snapshot(after)

    def long_press(self, x: int, y: int, duration_ms: int = 600, settle_sec: float = 0.4) -> ActionResult:
        return self._run_verified(
            action_name="long_press",
            adapter_name=self.control_driver.name,
            dispatch_fn=lambda: self.actions.long_press(x, y, duration_ms=duration_ms),
            settle_sec=settle_sec,
        )

    def type_text(self, text: str, clear_first: bool = False, settle_sec: float = 0.4) -> ActionResult:
        return self._run_verified(
            action_name="type",
            adapter_name="yadb",
            dispatch_fn=lambda: self.actions.input_text(text, clear_first=clear_first),
            settle_sec=settle_sec,
        )

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300, settle_sec: float = 0.4) -> ActionResult:
        return self._run_verified(
            action_name="swipe",
            adapter_name=self.control_driver.name,
            dispatch_fn=lambda: self.actions.swipe(x1, y1, x2, y2, duration_ms=duration_ms),
            settle_sec=settle_sec,
        )

    def keyevent(self, key: str, settle_sec: float = 0.4) -> ActionResult:
        return self._run_verified(
            action_name="keyevent",
            adapter_name=self.control_driver.name,
            dispatch_fn=lambda: self.actions.keyevent(key),
            settle_sec=settle_sec,
        )

    def wait_for(
        self,
        selector: Selector,
        expect_present: bool = True,
        timeout_sec: float = 5.0,
        poll_sec: float = 0.4,
    ) -> ActionResult:
        return wait_until(
            obs=self.obs,
            perceive_fn=lambda s: self._perceive(s, enable_ocr=False),
            selector=selector,
            expect_present=expect_present,
            timeout_sec=timeout_sec,
            poll_sec=poll_sec,
        )

    def run_flow_file(self, flow_path: str) -> Dict[str, Any]:
        flow = load_and_validate_flow(flow_path)
        return run_flow(self, flow)
