from __future__ import annotations

import io
import json
import runpy
import sys
from pathlib import Path

from engine.observability import StderrEventLogger


SOURCE_ROOT = Path(__file__).resolve().parents[1]
CLI_PATH = SOURCE_ROOT / "bin" / "ui-auto"


def test_event_logger_emits_allowlisted_json_metadata():
    stream = io.StringIO()
    logger = StderrEventLogger(level="info", stream=stream)

    logger.emit(
        "operation_started",
        "request-1",
        metadata={
            "operation": "doctor",
            "secret": "must-not-appear",
            "target": {"text": "private"},
        },
    )

    event = json.loads(stream.getvalue())
    assert event["event_name"] == "operation_started"
    assert event["request_id"] == "request-1"
    assert event["metadata"] == {"operation": "doctor"}
    assert "secret" not in stream.getvalue()
    assert "private" not in stream.getvalue()
    assert event["timestamp"].endswith("Z")


def test_logger_failure_is_isolated():
    class BrokenStream:
        def write(self, value):
            raise OSError("stderr unavailable")

        def flush(self):
            raise OSError("stderr unavailable")

    logger = StderrEventLogger(level="info", stream=BrokenStream())
    logger.emit("request_received", "request-2")


def test_cli_emits_correlated_lifecycle_events(monkeypatch):
    monkeypatch.setenv("UI_AUTO_LOG_LEVEL", "info")

    payload = {
        "schema_version": "1.0",
        "request_id": "observability-1",
        "operation": "doctor",
    }

    loaded = runpy.run_path(str(CLI_PATH))
    cli = loaded["_main_json"].__globals__

    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr("sys.stdout", stdout)
    monkeypatch.setattr("sys.stderr", stderr)

    class FakeRuntime:
        def doctor(self):
            return {"ok": True, "serial": "fake", "yadb": "ready"}

    cli["_create_android_runtime"] = lambda **kwargs: FakeRuntime()

    exit_code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())
    events = [json.loads(line) for line in stderr.getvalue().splitlines()]

    assert exit_code == 0
    assert response["status"] == "verified"
    assert len(stdout.getvalue().splitlines()) == 1
    assert [event["event_name"] for event in events] == [
        "request_received",
        "runtime_initialization_started",
        "runtime_initialization_completed",
        "operation_started",
        "operation_completed",
        "response_emitted",
    ]
    init_event = events[2]
    assert isinstance(init_event["duration_ms"], (int, float))
    assert init_event["duration_ms"] >= 0
    assert init_event["metadata"] == {
        "operation": "doctor",
        "status": "completed",
    }
    assert all(
        event["request_id"] == "observability-1"
        for event in events
    )
    assert all(
        "target" not in event["metadata"]
        and "serial" not in event["metadata"]
        for event in events
    )


def test_runtime_initialization_failure_emits_dedicated_event(monkeypatch):
    monkeypatch.setenv("UI_AUTO_LOG_LEVEL", "info")

    payload = {
        "schema_version": "1.0",
        "request_id": "runtime-init-failed",
        "operation": "doctor",
    }

    loaded = runpy.run_path(str(CLI_PATH))
    cli = loaded["_main_json"].__globals__

    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    stdout = io.StringIO()
    stderr = io.StringIO()
    monkeypatch.setattr("sys.stdout", stdout)
    monkeypatch.setattr("sys.stderr", stderr)

    class DeviceError(Exception):
        pass

    DeviceError.__module__ = "engine.adapters.android.device"

    def fail_runtime(**kwargs):
        raise DeviceError("runtime unavailable")

    cli["_create_android_runtime"] = fail_runtime

    exit_code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())
    events = [json.loads(line) for line in stderr.getvalue().splitlines()]

    assert exit_code == 6
    assert response["status"] == "failed"
    assert response["error"]["stage"] == "adapter"
    assert [event["event_name"] for event in events] == [
        "request_received",
        "runtime_initialization_started",
        "runtime_initialization_failed",
        "operation_failed",
        "response_emitted",
    ]

    failed_event = events[2]
    assert isinstance(failed_event["duration_ms"], (int, float))
    assert failed_event["duration_ms"] >= 0
    assert failed_event["metadata"] == {
        "operation": "doctor",
        "stage": "adapter",
        "error_code": "runtime_creation_failed",
    }


def test_runtime_initialization_logger_failure_does_not_change_result(monkeypatch):
    monkeypatch.setenv("UI_AUTO_LOG_LEVEL", "info")

    payload = {
        "schema_version": "1.0",
        "request_id": "runtime-init-logger-failure",
        "operation": "doctor",
    }

    loaded = runpy.run_path(str(CLI_PATH))
    cli = loaded["_main_json"].__globals__

    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
    stdout = io.StringIO()

    class BrokenStream:
        def write(self, value):
            raise OSError("stderr unavailable")

        def flush(self):
            raise OSError("stderr unavailable")

    monkeypatch.setattr("sys.stdout", stdout)
    monkeypatch.setattr("sys.stderr", BrokenStream())

    class FakeRuntime:
        def doctor(self):
            return {"ok": True, "serial": "fake", "yadb": "ready"}

    cli["_create_android_runtime"] = lambda **kwargs: FakeRuntime()

    exit_code = cli["main"](["--json-stdin"])
    response = json.loads(stdout.getvalue())

    assert exit_code == 0
    assert response["status"] == "verified"
    assert response["request_id"] == "runtime-init-logger-failure"
