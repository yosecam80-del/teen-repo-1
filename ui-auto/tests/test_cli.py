from __future__ import annotations

import io
import json

import pytest
import runpy
from pathlib import Path
import sys

SOURCE_ROOT = Path(__file__).resolve().parents[1]
if str(SOURCE_ROOT) not in sys.path:
    sys.path.insert(0, str(SOURCE_ROOT))

from engine.contracts import ActionResult, ActionStatus


CLI_PATH = SOURCE_ROOT / "bin" / "ui-auto"


class FakeRuntime:
    def doctor(self):
        return {"ok": True, "serial": "fake-device", "yadb": "ready"}

    def type_text(self, text, clear_first=False, settle_sec=0.4):
        return ActionResult(
            status=ActionStatus.VERIFIED,
            action="type",
            adapter="fake",
            duration_ms=1.0,
            verified_by="fake_postcondition",
            evidence={"before_snapshot": "before-1", "after_snapshot": "after-1"},
        )


def _load_cli(monkeypatch, stdin_text):
    monkeypatch.setenv("UI_AUTO_LOG_LEVEL", "off")
    loaded = runpy.run_path(str(CLI_PATH))
    cli = loaded["_main_json"].__globals__
    monkeypatch.setattr("sys.stdin", io.StringIO(stdin_text))
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr("sys.stdout", stdout)
    monkeypatch.setattr("sys.stderr", stderr)
    return cli, stdout, stderr


def test_json_doctor_emits_verified_contract_and_clean_stdout(monkeypatch):
    payload = {
        "schema_version": "1.0",
        "request_id": "doctor-1",
        "operation": "doctor",
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))
    cli["_create_android_runtime"] = lambda *args, **kwargs: FakeRuntime()

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 0
    assert response["request_id"] == "doctor-1"
    assert response["status"] == "verified"
    assert response["evidence"]["source"] == "android_diagnostics"
    assert stderr.getvalue() == ""


def test_invalid_request_is_rejected_before_runtime_creation(monkeypatch):
    payload = {
        "schema_version": "1.0",
        "request_id": "bad-1",
        "operation": "unknown_operation",
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))
    calls = []
    cli["_create_android_runtime"] = lambda **kwargs: calls.append(kwargs)

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 2
    assert calls == []
    assert response["status"] == "rejected"
    assert response["error"]["code"] == "invalid_request"
    assert stderr.getvalue()


def test_invalid_json_returns_machine_response(monkeypatch):
    cli, stdout, stderr = _load_cli(monkeypatch, '{"request_id":')
    cli["_create_android_runtime"] = lambda **kwargs: (_ for _ in ()).throw(
        AssertionError("runtime must not be created")
    )

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 2
    assert response["status"] == "rejected"
    assert response["error"]["code"] == "invalid_json"
    assert stderr.getvalue()


def test_verified_action_uses_real_action_evidence(monkeypatch):
    payload = {
        "schema_version": "1.0",
        "request_id": "type-1",
        "operation": "type_text",
        "target": {"text": "hello"},
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))
    cli["_create_android_runtime"] = lambda *args, **kwargs: FakeRuntime()

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 0
    assert response["status"] == "verified"
    assert response["evidence"]["source"] == "fake_postcondition"
    assert response["evidence"]["snapshot_refs"] == ["before-1", "after-1"]
    assert stderr.getvalue() == ""


def test_adapter_creation_failure_maps_to_exit_six(monkeypatch):
    payload = {
        "schema_version": "1.0",
        "request_id": "adapter-1",
        "operation": "doctor",
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))

    class DeviceError(Exception):
        pass

    DeviceError.__module__ = "engine.adapters.android.device"
    cli["_create_android_runtime"] = lambda **kwargs: (_ for _ in ()).throw(
        DeviceError("device unavailable")
    )

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 6
    assert response["status"] == "failed"
    assert response["error"]["stage"] == "adapter"
    assert stderr.getvalue()


def test_legacy_doctor_cli_is_preserved(monkeypatch):
    cli, stdout, stderr = _load_cli(monkeypatch, "")
    cli["_create_android_runtime"] = lambda *args, **kwargs: FakeRuntime()

    code = cli["main"](["doctor"])
    result = json.loads(stdout.getvalue())

    assert code == 0
    assert result["ok"] is True
    assert stderr.getvalue() == ""


@pytest.mark.parametrize(
    ("action_status", "expected_exit", "expected_status"),
    [
        (ActionStatus.VERIFIED, 0, "verified"),
        (ActionStatus.FAILED, 1, "failed"),
        (ActionStatus.REJECTED, 2, "rejected"),
        (ActionStatus.UNKNOWN, 4, "unknown"),
        (ActionStatus.EXECUTED_UNVERIFIED, 5, "executed_unverified"),
    ],
)
def test_json_action_status_exit_code_matrix(
    monkeypatch,
    action_status,
    expected_exit,
    expected_status,
):
    payload = {
        "schema_version": "1.0",
        "request_id": "matrix-1",
        "operation": "type_text",
        "target": {"text": "matrix"},
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))

    class OutcomeRuntime:
        def type_text(self, text, clear_first=False, settle_sec=0.4):
            return ActionResult(
                status=action_status,
                action="type",
                adapter="fake",
                duration_ms=1.0,
                reason="simulated_outcome",
                evidence={
                    "before_snapshot": "before-matrix",
                    "after_snapshot": "after-matrix",
                },
                verified_by=(
                    "fake_postcondition"
                    if action_status == ActionStatus.VERIFIED
                    else None
                ),
            )

    cli["_create_android_runtime"] = lambda **kwargs: OutcomeRuntime()

    code = cli["main"](["--json-stdin"])
    lines = stdout.getvalue().splitlines()

    assert code == expected_exit
    assert len(lines) == 1
    response = json.loads(lines[0])
    assert response["request_id"] == "matrix-1"
    assert response["status"] == expected_status
    assert response["ok"] is (expected_status == "verified")

    if expected_status == "verified":
        assert response["evidence"]["source"] == "fake_postcondition"
        assert stderr.getvalue() == ""
    else:
        assert "ui-auto:" in stderr.getvalue()


def test_policy_rejection_maps_to_exit_three(monkeypatch):
    cli, _, _ = _load_cli(monkeypatch, "")
    response = cli["_error"](
        "policy-1",
        cli["ResponseStatus"].REJECTED,
        "policy_rejected",
        "blocked by policy",
        "policy",
    )

    assert cli["_exit_code"](response) == 3


@pytest.mark.parametrize(
    "raw",
    [
        '{"schema_version":"1.0","request_id":"dup","request_id":"again","operation":"doctor"}',
        '{"schema_version":"1.0","request_id":"nan","operation":"doctor","options":{"value":NaN}}',
    ],
)
def test_strict_json_rejects_duplicate_keys_and_nonfinite_numbers(
    monkeypatch,
    raw,
):
    cli, stdout, stderr = _load_cli(monkeypatch, raw)
    calls = []
    cli["_create_android_runtime"] = lambda **kwargs: calls.append(kwargs)

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 2
    assert calls == []
    assert response["status"] == "rejected"
    assert response["error"]["code"] == "invalid_json"
    assert stderr.getvalue()


def test_unknown_json_option_is_rejected_before_runtime_creation(monkeypatch):
    payload = {
        "schema_version": "1.0",
        "request_id": "bad-option",
        "operation": "doctor",
        "options": {"unexpected_option": True},
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))
    calls = []
    cli["_create_android_runtime"] = lambda **kwargs: calls.append(kwargs)

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 2
    assert calls == []
    assert response["status"] == "rejected"
    assert response["error"]["code"] == "invalid_request"
    assert stderr.getvalue()


def test_invalid_selector_is_rejected_before_runtime_creation(monkeypatch):
    payload = {
        "schema_version": "1.0",
        "request_id": "bad-selector",
        "operation": "find",
        "target": {},
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))
    calls = []
    cli["_create_android_runtime"] = lambda **kwargs: calls.append(kwargs)

    code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert code == 2
    assert calls == []
    assert response["status"] == "rejected"
    assert response["error"]["code"] == "invalid_request"
    assert stderr.getvalue()


def test_ambiguous_find_maps_to_unknown_and_exit_four(monkeypatch):
    payload = {
        "schema_version": "1.0",
        "request_id": "ambiguous-1",
        "operation": "find",
        "target": {"text": "Continue"},
    }
    cli, stdout, stderr = _load_cli(monkeypatch, json.dumps(payload))

    class AmbiguousRuntime:
        def find(self, selector, enable_ocr=False, max_scrolls=0, scroll_dir="down"):
            return {
                "ok": False,
                "ambiguous": True,
                "reason": "multiple_candidates",
                "candidate_count": 2,
            }

    cli["_create_android_runtime"] = lambda **kwargs: AmbiguousRuntime()

    code = cli["main"](["--json-stdin"])
    lines = stdout.getvalue().splitlines()

    assert code == 4
    assert len(lines) == 1
    response = json.loads(lines[0])
    assert response["status"] == "unknown"
    assert response["error"]["code"] == "ambiguous_target"
    assert response["error"]["stage"] == "reasoning"
    assert stderr.getvalue()
