from __future__ import annotations

import io
import json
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
