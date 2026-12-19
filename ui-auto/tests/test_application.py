"""Tests for the Application use-case boundary."""

from __future__ import annotations

import json

from engine.application import UiAutoApplication
from engine.contracts import ActionResult, ActionStatus


class FakeRuntime:
    def __init__(self) -> None:
        self.wait_calls = []

    def wait_for(
        self,
        selector,
        expect_present=True,
        timeout_sec=5.0,
        poll_sec=0.4,
    ):
        self.wait_calls.append(
            (selector, expect_present, timeout_sec, poll_sec)
        )
        return ActionResult(
            status=ActionStatus.VERIFIED,
            action="wait",
            adapter="fake",
            duration_ms=1.0,
            verified_by="fake_wait",
        )


def test_application_owns_flow_file_loading_and_execution(tmp_path):
    flow_file = tmp_path / "flow.json"
    flow_file.write_text(
        json.dumps({
            "name": "application-boundary",
            "steps": [{
                "action": "wait",
                "selector": {"text": "Ready", "exact": True},
            }],
        }),
        encoding="utf-8",
    )

    runtime = FakeRuntime()
    app = UiAutoApplication(runtime)
    result = app.run_flow_file(str(flow_file))

    assert result["ok"] is True
    assert result["flow_name"] == "application-boundary"
    assert result["completed_steps"] == 1
    assert len(runtime.wait_calls) == 1
    assert runtime.wait_calls[0][1] is True
