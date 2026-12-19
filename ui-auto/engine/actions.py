"""Action Engine: routes text input to YADB and touch/swipe/key to UI2/ADB control driver.

Never self-certifies ActionStatus.VERIFIED and never falls back silently.
"""

from __future__ import annotations

from typing import Optional

from .contracts import ActionResult, ActionStatus
from .control_drivers import ControlDriver
from .yadb import YadbProvider


class ActionEngine:
    def __init__(self, yadb: YadbProvider, control_driver: ControlDriver) -> None:
        self.yadb = yadb
        self.control_driver = control_driver

    def _validate_point(
        self,
        action: str,
        x: int,
        y: int,
        screen_width: Optional[int],
        screen_height: Optional[int],
    ) -> Optional[ActionResult]:
        if x < 0 or y < 0:
            return ActionResult(
                status=ActionStatus.REJECTED,
                action=action,
                adapter=self.control_driver.name,
                duration_ms=0.0,
                reason="negative_coordinates",
                evidence={"x": x, "y": y},
            )
        if screen_width is not None and x >= screen_width:
            return ActionResult(
                status=ActionStatus.REJECTED,
                action=action,
                adapter=self.control_driver.name,
                duration_ms=0.0,
                reason="x_out_of_bounds",
                evidence={"x": x, "screen_width": screen_width},
            )
        if screen_height is not None and y >= screen_height:
            return ActionResult(
                status=ActionStatus.REJECTED,
                action=action,
                adapter=self.control_driver.name,
                duration_ms=0.0,
                reason="y_out_of_bounds",
                evidence={"y": y, "screen_height": screen_height},
            )
        return None

    def tap(
        self,
        x: int,
        y: int,
        screen_width: Optional[int] = None,
        screen_height: Optional[int] = None,
        timeout: float = 10.0,
    ) -> ActionResult:
        bad = self._validate_point("tap", x, y, screen_width, screen_height)
        if bad is not None:
            return bad
        res = self.control_driver.tap(x, y, timeout=timeout)
        if not res.ok:
            return ActionResult(
                status=ActionStatus.FAILED,
                action="tap",
                adapter=self.control_driver.name,
                duration_ms=res.duration_ms,
                exit_code=res.returncode,
                reason="control_tap_timeout" if res.timed_out else "control_tap_failed",
                evidence={"x": x, "y": y, "stderr": res.stderr.strip()},
            )
        return ActionResult(
            status=ActionStatus.EXECUTED_UNVERIFIED,
            action="tap",
            adapter=self.control_driver.name,
            duration_ms=res.duration_ms,
            exit_code=res.returncode,
            reason="dispatched_awaiting_verification",
            evidence={"x": x, "y": y},
        )

    def long_press(
        self,
        x: int,
        y: int,
        duration_ms: int = 600,
        screen_width: Optional[int] = None,
        screen_height: Optional[int] = None,
        timeout: float = 15.0,
    ) -> ActionResult:
        bad = self._validate_point("long_press", x, y, screen_width, screen_height)
        if bad is not None:
            return bad
        if duration_ms <= 0:
            return ActionResult(
                status=ActionStatus.REJECTED,
                action="long_press",
                adapter=self.control_driver.name,
                duration_ms=0.0,
                reason="invalid_duration_ms",
                evidence={"duration_ms": duration_ms},
            )
        res = self.control_driver.long_press(x, y, duration_ms=duration_ms, timeout=timeout)
        if not res.ok:
            return ActionResult(
                status=ActionStatus.FAILED,
                action="long_press",
                adapter=self.control_driver.name,
                duration_ms=res.duration_ms,
                exit_code=res.returncode,
                reason="control_long_press_timeout" if res.timed_out else "control_long_press_failed",
                evidence={"x": x, "y": y, "duration_ms": duration_ms, "stderr": res.stderr.strip()},
            )
        return ActionResult(
            status=ActionStatus.EXECUTED_UNVERIFIED,
            action="long_press",
            adapter=self.control_driver.name,
            duration_ms=res.duration_ms,
            exit_code=res.returncode,
            reason="dispatched_awaiting_verification",
            evidence={"x": x, "y": y, "duration_ms": duration_ms},
        )

    def swipe(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration_ms: int = 300,
        timeout: float = 15.0,
    ) -> ActionResult:
        if min(x1, y1, x2, y2) < 0 or duration_ms <= 0:
            return ActionResult(
                status=ActionStatus.REJECTED,
                action="swipe",
                adapter=self.control_driver.name,
                duration_ms=0.0,
                reason="invalid_swipe_params",
                evidence={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "duration_ms": duration_ms},
            )
        res = self.control_driver.swipe(x1, y1, x2, y2, duration_ms=duration_ms, timeout=timeout)
        if not res.ok:
            return ActionResult(
                status=ActionStatus.FAILED,
                action="swipe",
                adapter=self.control_driver.name,
                duration_ms=res.duration_ms,
                exit_code=res.returncode,
                reason="control_swipe_timeout" if res.timed_out else "control_swipe_failed",
                evidence={"stderr": res.stderr.strip()},
            )
        return ActionResult(
            status=ActionStatus.EXECUTED_UNVERIFIED,
            action="swipe",
            adapter=self.control_driver.name,
            duration_ms=res.duration_ms,
            exit_code=res.returncode,
            reason="dispatched_awaiting_verification",
            evidence={"x1": x1, "y1": y1, "x2": x2, "y2": y2, "duration_ms": duration_ms},
        )

    def keyevent(self, key: str, timeout: float = 10.0) -> ActionResult:
        if not key or not key.strip():
            return ActionResult(
                status=ActionStatus.REJECTED,
                action="keyevent",
                adapter=self.control_driver.name,
                duration_ms=0.0,
                reason="empty_keyevent",
            )
        res = self.control_driver.keyevent(key.strip(), timeout=timeout)
        if not res.ok:
            return ActionResult(
                status=ActionStatus.FAILED,
                action="keyevent",
                adapter=self.control_driver.name,
                duration_ms=res.duration_ms,
                exit_code=res.returncode,
                reason="control_keyevent_timeout" if res.timed_out else "control_keyevent_failed",
                evidence={"key": key.strip(), "stderr": res.stderr.strip()},
            )
        return ActionResult(
            status=ActionStatus.EXECUTED_UNVERIFIED,
            action="keyevent",
            adapter=self.control_driver.name,
            duration_ms=res.duration_ms,
            exit_code=res.returncode,
            reason="dispatched_awaiting_verification",
            evidence={"key": key.strip()},
        )

    def input_text(self, text: str, clear_first: bool = False, timeout: float = 15.0) -> ActionResult:
        if not text:
            return ActionResult(
                status=ActionStatus.REJECTED,
                action="type",
                adapter="yadb",
                duration_ms=0.0,
                reason="empty_text",
            )
        total_ms = 0.0
        if clear_first:
            clr = self.yadb.clear_text(timeout=timeout)
            total_ms += clr.duration_ms
            if not clr.ok:
                return ActionResult(
                    status=ActionStatus.FAILED,
                    action="type",
                    adapter="yadb",
                    duration_ms=total_ms,
                    exit_code=clr.returncode,
                    reason="yadb_keyboard_clear_failed",
                    evidence={"stderr": clr.stderr.strip()},
                )
        res = self.yadb.input_text(text, timeout=timeout)
        total_ms += res.duration_ms
        if not res.ok:
            return ActionResult(
                status=ActionStatus.FAILED,
                action="type",
                adapter="yadb",
                duration_ms=total_ms,
                exit_code=res.returncode,
                reason="yadb_keyboard_timeout" if res.timed_out else "yadb_keyboard_failed",
                evidence={"length": len(text), "clear_first": clear_first, "stderr": res.stderr.strip()},
            )
        return ActionResult(
            status=ActionStatus.EXECUTED_UNVERIFIED,
            action="type",
            adapter="yadb",
            duration_ms=total_ms,
            exit_code=res.returncode,
            reason="dispatched_awaiting_verification",
            evidence={"length": len(text), "clear_first": clear_first},
        )
