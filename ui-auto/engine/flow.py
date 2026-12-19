"""Flow Engine: validates JSON flow schema and executes steps with bounded retry and verification."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol

from .contracts import ActionResult, ActionStatus
from .reasoning import Selector

SUPPORTED_STEPS = {"tap", "type", "swipe", "long_press", "keyevent", "wait"}
MAX_ALLOWED_RETRIES = 5


class FlowError(ValueError):
    """Raised when a flow definition fails schema validation."""


class FlowRuntimeProtocol(Protocol):
    def tap_selector(
        self,
        selector: Selector,
        enable_ocr: bool = False,
        max_scrolls: int = 0,
        scroll_dir: str = "down",
        settle_sec: float = 0.4,
    ) -> ActionResult: ...

    def type_text(self, text: str, clear_first: bool = False, settle_sec: float = 0.4) -> ActionResult: ...
    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300, settle_sec: float = 0.4) -> ActionResult: ...
    def long_press(self, x: int, y: int, duration_ms: int = 600, settle_sec: float = 0.4) -> ActionResult: ...
    def keyevent(self, key: str, settle_sec: float = 0.4) -> ActionResult: ...
    def wait_for(
        self,
        selector: Selector,
        expect_present: bool = True,
        timeout_sec: float = 5.0,
        poll_sec: float = 0.4,
    ) -> ActionResult: ...


def _parse_selector(raw: Any, step_idx: int) -> Selector:
    if not isinstance(raw, dict):
        raise FlowError(f"Step {step_idx}: selector must be an object")
    sel = Selector(
        text=raw.get("text"),
        exact=bool(raw.get("exact", False)),
        regex=raw.get("regex"),
        resource_id=raw.get("resource_id"),
        content_desc=raw.get("content_desc"),
        require_clickable=bool(raw.get("require_clickable", False)),
        require_enabled=bool(raw.get("require_enabled", False)),
    )
    if not any([sel.text is not None, sel.regex, sel.resource_id, sel.content_desc]):
        raise FlowError(f"Step {step_idx}: selector requires at least one matching field")
    return sel


def validate_flow_schema(flow: Any) -> Dict[str, Any]:
    if not isinstance(flow, dict):
        raise FlowError("Flow root must be a JSON object")
    steps = flow.get("steps")
    if not isinstance(steps, list) or len(steps) == 0:
        raise FlowError("Flow requires a non-empty 'steps' list")

    for idx, step in enumerate(steps):
        if not isinstance(step, dict):
            raise FlowError(f"Step {idx}: must be an object")
        stype = step.get("action")
        if stype not in SUPPORTED_STEPS:
            raise FlowError(f"Step {idx}: unsupported action '{stype}'")

        max_retries = step.get("max_retries", 0)
        if not isinstance(max_retries, int) or isinstance(max_retries, bool) or max_retries < 0 or max_retries > MAX_ALLOWED_RETRIES:
            raise FlowError(f"Step {idx}: max_retries must be integer in [0..{MAX_ALLOWED_RETRIES}]")

        timeout_sec = step.get("timeout_sec", 5.0)
        if not isinstance(timeout_sec, (int, float)) or isinstance(timeout_sec, bool) or timeout_sec <= 0:
            raise FlowError(f"Step {idx}: timeout_sec must be > 0")

        for cond_key in ("precondition", "postcondition"):
            if cond_key in step and step[cond_key] is not None:
                cond = step[cond_key]
                if not isinstance(cond, dict) or "selector" not in cond:
                    raise FlowError(f"Step {idx}: {cond_key} requires 'selector'")
                _parse_selector(cond["selector"], idx)
                if "present" in cond and not isinstance(cond["present"], bool):
                    raise FlowError(f"Step {idx}: {cond_key}.present must be boolean")

        if stype == "tap":
            _parse_selector(step.get("selector"), idx)
        elif stype == "wait":
            _parse_selector(step.get("selector"), idx)
        elif stype == "type":
            txt = step.get("text")
            if not isinstance(txt, str) or not txt:
                raise FlowError(f"Step {idx}: 'type' requires non-empty string 'text'")
        elif stype == "long_press":
            for k in ("x", "y"):
                if not isinstance(step.get(k), int) or isinstance(step.get(k), bool):
                    raise FlowError(f"Step {idx}: 'long_press' requires integer '{k}'")
        elif stype == "swipe":
            for k in ("x1", "y1", "x2", "y2"):
                if not isinstance(step.get(k), int) or isinstance(step.get(k), bool):
                    raise FlowError(f"Step {idx}: 'swipe' requires integer '{k}'")
        elif stype == "keyevent":
            key = step.get("key")
            if not isinstance(key, str) or not key.strip():
                raise FlowError(f"Step {idx}: 'keyevent' requires non-empty string 'key'")

    return flow


def load_and_validate_flow(flow_path: str) -> Dict[str, Any]:
    path = Path(flow_path)
    if not path.is_file():
        raise FlowError(f"Flow file not found: {flow_path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise FlowError(f"Invalid JSON in flow file: {exc}") from exc
    return validate_flow_schema(data)


def run_flow(runtime: FlowRuntimeProtocol, flow: Dict[str, Any]) -> Dict[str, Any]:
    validated = validate_flow_schema(flow)
    name = str(validated.get("name", "unnamed_flow"))
    stop_on_fail = bool(validated.get("stop_on_fail", True))
    steps: List[Dict[str, Any]] = validated["steps"]

    t0 = time.monotonic()
    records: List[Dict[str, Any]] = []
    overall_ok = True

    for idx, step in enumerate(steps):
        stype = step["action"]
        max_retries = int(step.get("max_retries", 0))
        timeout_sec = float(step.get("timeout_sec", 5.0))
        precond = step.get("precondition")
        postcond = step.get("postcondition")

        if isinstance(precond, dict):
            pre_sel = _parse_selector(precond["selector"], idx)
            pre_present = bool(precond.get("present", True))
            pre_res = runtime.wait_for(pre_sel, expect_present=pre_present, timeout_sec=timeout_sec)
            if not pre_res.ok:
                rec = {
                    "step": idx,
                    "action": stype,
                    "status": ActionStatus.REJECTED.value,
                    "reason": f"precondition_failed:{pre_res.reason}",
                    "attempts": 0,
                }
                records.append(rec)
                overall_ok = False
                if stop_on_fail:
                    break
                continue

        attempts = 0
        final_res: Optional[ActionResult] = None
        while True:
            attempts += 1
            res = _dispatch_single_step(runtime, step, timeout_sec=timeout_sec)
            if res.ok and isinstance(postcond, dict):
                post_sel = _parse_selector(postcond["selector"], idx)
                post_present = bool(postcond.get("present", True))
                res = runtime.wait_for(post_sel, expect_present=post_present, timeout_sec=timeout_sec)
            final_res = res
            if res.ok or res.status == ActionStatus.REJECTED or attempts > max_retries:
                break

        assert final_res is not None
        rec = {
            "step": idx,
            "action": stype,
            "status": final_res.status.value,
            "ok": final_res.ok,
            "reason": final_res.reason,
            "attempts": attempts,
            "result": final_res.to_dict(),
        }
        records.append(rec)

        if not final_res.ok:
            overall_ok = False
            if stop_on_fail:
                break

    elapsed_ms = round((time.monotonic() - t0) * 1000.0, 2)
    return {
        "ok": overall_ok,
        "flow_name": name,
        "duration_ms": elapsed_ms,
        "completed_steps": len(records),
        "total_steps": len(steps),
        "steps": records,
    }


def _dispatch_single_step(runtime: FlowRuntimeProtocol, step: Dict[str, Any], timeout_sec: float) -> ActionResult:
    stype = step["action"]
    if stype == "tap":
        sel = _parse_selector(step["selector"], -1)
        return runtime.tap_selector(
            sel,
            enable_ocr=bool(step.get("ocr", False)),
            max_scrolls=int(step.get("scroll", 0)),
            scroll_dir=str(step.get("scroll_dir", "down")),
            settle_sec=float(step.get("settle_sec", 0.4)),
        )
    if stype == "type":
        return runtime.type_text(
            str(step["text"]),
            clear_first=bool(step.get("clear", False)),
            settle_sec=float(step.get("settle_sec", 0.4)),
        )
    if stype == "swipe":
        return runtime.swipe(
            int(step["x1"]),
            int(step["y1"]),
            int(step["x2"]),
            int(step["y2"]),
            duration_ms=int(step.get("duration_ms", 300)),
            settle_sec=float(step.get("settle_sec", 0.4)),
        )
    if stype == "long_press":
        return runtime.long_press(
            int(step["x"]),
            int(step["y"]),
            duration_ms=int(step.get("duration_ms", 600)),
            settle_sec=float(step.get("settle_sec", 0.4)),
        )
    if stype == "keyevent":
        return runtime.keyevent(
            str(step["key"]),
            settle_sec=float(step.get("settle_sec", 0.4)),
        )
    if stype == "wait":
        sel = _parse_selector(step["selector"], -1)
        return runtime.wait_for(
            sel,
            expect_present=bool(step.get("present", True)),
            timeout_sec=timeout_sec,
            poll_sec=float(step.get("poll_sec", 0.4)),
        )
    return ActionResult(
        status=ActionStatus.REJECTED,
        action=str(stype),
        adapter="flow",
        duration_ms=0.0,
        reason="unsupported_step_action",
    )
