"""Verification layer: sole authority permitted to emit ActionStatus.VERIFIED."""

from __future__ import annotations

import time
from typing import Callable, List, Optional

from .contracts import ActionResult, ActionStatus, Node, Snapshot
from .observation import ObservationManager
from .reasoning import Selector, select_target


def verify_snapshot_changed(
    action_result: ActionResult,
    before: Snapshot,
    after: Snapshot,
) -> ActionResult:
    if action_result.status != ActionStatus.EXECUTED_UNVERIFIED:
        return action_result

    if not after.is_usable:
        return ActionResult(
            status=ActionStatus.UNKNOWN,
            action=action_result.action,
            adapter=action_result.adapter,
            duration_ms=action_result.duration_ms,
            exit_code=action_result.exit_code,
            reason="post_snapshot_unusable",
            evidence={**action_result.evidence, "after_errors": after.errors},
        )

    xml_changed = (
        before.xml_sha256 is not None
        and after.xml_sha256 is not None
        and before.xml_sha256 != after.xml_sha256
    )
    png_changed = (
        before.screenshot_sha256 is not None
        and after.screenshot_sha256 is not None
        and before.screenshot_sha256 != after.screenshot_sha256
    )

    if xml_changed or png_changed:
        return ActionResult(
            status=ActionStatus.VERIFIED,
            action=action_result.action,
            adapter=action_result.adapter,
            duration_ms=action_result.duration_ms,
            exit_code=action_result.exit_code,
            reason="postcondition_ui_changed",
            verified_by="yadb_snapshot_diff",
            evidence={
                **action_result.evidence,
                "before_snapshot": before.snapshot_id,
                "after_snapshot": after.snapshot_id,
                "xml_changed": xml_changed,
                "png_changed": png_changed,
            },
        )

    return ActionResult(
        status=ActionStatus.FAILED,
        action=action_result.action,
        adapter=action_result.adapter,
        duration_ms=action_result.duration_ms,
        exit_code=action_result.exit_code,
        reason="postcondition_no_ui_change",
        evidence={
            **action_result.evidence,
            "before_snapshot": before.snapshot_id,
            "after_snapshot": after.snapshot_id,
            "xml_changed": False,
            "png_changed": False,
        },
    )


def verify_selector_state(
    action_result: ActionResult,
    after_snapshot: Snapshot,
    nodes: List[Node],
    selector: Selector,
    expect_present: bool = True,
) -> ActionResult:
    if action_result.status != ActionStatus.EXECUTED_UNVERIFIED:
        return action_result

    if not after_snapshot.is_usable:
        return ActionResult(
            status=ActionStatus.UNKNOWN,
            action=action_result.action,
            adapter=action_result.adapter,
            duration_ms=action_result.duration_ms,
            exit_code=action_result.exit_code,
            reason="post_snapshot_unusable",
            evidence={**action_result.evidence, "after_errors": after_snapshot.errors},
        )

    sel = select_target(nodes, selector)
    if sel.ambiguous:
        return ActionResult(
            status=ActionStatus.UNKNOWN,
            action=action_result.action,
            adapter=action_result.adapter,
            duration_ms=action_result.duration_ms,
            exit_code=action_result.exit_code,
            reason=f"postcondition_{sel.reason}",
            evidence={**action_result.evidence, "candidate_count": len(sel.candidates)},
        )

    matched = sel.selected is not None
    condition_met = matched if expect_present else (not matched)
    if condition_met:
        return ActionResult(
            status=ActionStatus.VERIFIED,
            action=action_result.action,
            adapter=action_result.adapter,
            duration_ms=action_result.duration_ms,
            exit_code=action_result.exit_code,
            reason="postcondition_present" if expect_present else "postcondition_absent",
            verified_by="yadb_selector_postcondition",
            evidence={
                **action_result.evidence,
                "after_snapshot": after_snapshot.snapshot_id,
                "expect_present": expect_present,
                "matched": matched,
            },
        )

    return ActionResult(
        status=ActionStatus.FAILED,
        action=action_result.action,
        adapter=action_result.adapter,
        duration_ms=action_result.duration_ms,
        exit_code=action_result.exit_code,
        reason="postcondition_expected_present_missing" if expect_present else "postcondition_expected_absent_still_present",
        evidence={
            **action_result.evidence,
            "after_snapshot": after_snapshot.snapshot_id,
            "expect_present": expect_present,
            "matched": matched,
        },
    )


def wait_until(
    obs: ObservationManager,
    perceive_fn: Callable[[Snapshot], List[Node]],
    selector: Selector,
    expect_present: bool = True,
    timeout_sec: float = 5.0,
    poll_sec: float = 0.4,
    clock_fn: Optional[Callable[[], float]] = None,
    sleep_fn: Optional[Callable[[float], None]] = None,
) -> ActionResult:
    now = clock_fn or time.monotonic
    sleep = sleep_fn or time.sleep
    t0 = now()
    last_reason = "timeout_no_snapshot"
    last_snap_id: Optional[str] = None
    attempts = 0

    while True:
        attempts += 1
        snap = obs.capture(include_xml=True, include_screenshot=False)
        try:
            last_snap_id = snap.snapshot_id
            if not snap.is_usable:
                last_reason = "snapshot_unusable"
            else:
                nodes = perceive_fn(snap)
                sel = select_target(nodes, selector)
                if sel.ambiguous:
                    return ActionResult(
                        status=ActionStatus.UNKNOWN,
                        action="wait",
                        adapter="yadb",
                        duration_ms=(now() - t0) * 1000.0,
                        reason=f"wait_{sel.reason}",
                        evidence={"attempts": attempts, "snapshot_id": snap.snapshot_id},
                    )
                matched = sel.selected is not None
                if (matched and expect_present) or ((not matched) and (not expect_present)):
                    return ActionResult(
                        status=ActionStatus.VERIFIED,
                        action="wait",
                        adapter="yadb",
                        duration_ms=(now() - t0) * 1000.0,
                        exit_code=0,
                        reason="wait_present_met" if expect_present else "wait_absent_met",
                        verified_by="yadb_wait_poll",
                        evidence={"attempts": attempts, "snapshot_id": snap.snapshot_id},
                    )
                last_reason = "waiting_for_present" if expect_present else "waiting_for_absent"
        finally:
            obs.cleanup_snapshot(snap)

        if (now() - t0) >= timeout_sec:
            return ActionResult(
                status=ActionStatus.FAILED,
                action="wait",
                adapter="yadb",
                duration_ms=(now() - t0) * 1000.0,
                reason=f"wait_timeout:{last_reason}",
                evidence={"attempts": attempts, "last_snapshot_id": last_snap_id, "timeout_sec": timeout_sec},
            )
        sleep(min(poll_sec, max(0.0, timeout_sec - (now() - t0))))
