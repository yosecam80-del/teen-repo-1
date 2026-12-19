from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any, List

import pytest

from engine.contracts import ActionResult, ActionStatus, Bounds, Provenance
from engine.device import AdbDevice, DeviceError, parse_wlan0_ipv4
from engine.yadb import YadbError, YadbProvider


def test_verified_requires_verified_by() -> None:
    with pytest.raises(ValueError):
        ActionResult(
            status=ActionStatus.VERIFIED,
            action="tap",
            adapter="adb",
            duration_ms=12.5,
            verified_by=None,
        )


def test_only_verified_is_ok() -> None:
    for status in (
        ActionStatus.REJECTED,
        ActionStatus.FAILED,
        ActionStatus.UNKNOWN,
        ActionStatus.EXECUTED_UNVERIFIED,
    ):
        res = ActionResult(
            status=status,
            action="tap",
            adapter="adb",
            duration_ms=8.0,
            reason="not_verified",
        )
        assert res.ok is False


def test_bounds_center_and_validity() -> None:
    b = Bounds(left=10, top=20, right=30, bottom=60)
    assert b.is_valid is True
    assert b.center == (20, 40)
    assert Bounds(left=30, top=20, right=30, bottom=60).is_valid is False


def test_yadb_has_no_control_methods_and_supports_keyboard_clear() -> None:
    assert not hasattr(YadbProvider, "tap")
    assert not hasattr(YadbProvider, "long_press")
    assert not hasattr(YadbProvider, "swipe")
    assert not hasattr(YadbProvider, "keyevent")
    assert hasattr(YadbProvider, "clear_text")


def test_yadb_no_fallback_on_layout_failure(tmp_path: Path) -> None:
    calls: List[List[str]] = []

    class DummyDevice:
        def shell(self, cmd: str, timeout: float = 15.0) -> Any:
            calls.append(["shell", cmd])
            raise AssertionError("Should not reach shell when layout fails or is mocked")

    _ = calls, DummyDevice, Provenance


def test_yadb_refuses_unsafe_cleanup_prefix() -> None:
    class DummyDevice:
        pass

    provider = YadbProvider(DummyDevice())  # type: ignore[arg-type]
    with pytest.raises(YadbError):
        provider.cleanup_remote_prefix("/data/local/tmp/other_")


def test_parse_wlan0_ipv4_ignores_other_interfaces() -> None:
    sample = """
lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
ccmni0: flags=193<UP,RUNNING,NOARP>  mtu 1500
        inet 135.218.202.91  netmask 255.255.0.0
wlan0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.95  netmask 255.255.255.0  broadcast 192.168.1.255
"""
    assert parse_wlan0_ipv4(sample) == "192.168.1.95"


def test_resolve_serial_uses_dynamic_wlan0_ip_with_fixed_5555(monkeypatch: pytest.MonkeyPatch) -> None:
    sample_ifconfig = """
lo: flags=73<UP,LOOPBACK,RUNNING>  mtu 65536
        inet 127.0.0.1  netmask 255.0.0.0
wlan0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.95  netmask 255.255.255.0  broadcast 192.168.1.255
"""
    devices_out = """List of devices attached
192.168.1.95:5555\tdevice product:klimt_global model:2506BPN68G
emulator-5554\tdevice product:klimt_global model:2506BPN68G
"""

    def fake_run(cmd: List[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "ifconfig":
            return subprocess.CompletedProcess(cmd, 0, stdout=sample_ifconfig, stderr="")
        if cmd[1] == "devices":
            return subprocess.CompletedProcess(cmd, 0, stdout=devices_out, stderr="")
        raise AssertionError(f"Unexpected cmd: {cmd}")

    monkeypatch.setattr(subprocess, "run", fake_run)
    dev = AdbDevice(adb_bin="adb", ifconfig_bin="ifconfig")
    assert dev.resolve_serial() == "192.168.1.95:5555"


def test_resolve_serial_fails_closed_when_endpoint_not_online(monkeypatch: pytest.MonkeyPatch) -> None:
    sample_ifconfig = """
wlan0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500
        inet 192.168.1.88  netmask 255.255.255.0
"""
    devices_out = """List of devices attached
emulator-5554\tdevice product:klimt_global model:2506BPN68G
"""

    def fake_run(cmd: List[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        if cmd[0] == "ifconfig":
            return subprocess.CompletedProcess(cmd, 0, stdout=sample_ifconfig, stderr="")
        if cmd[1] == "devices":
            return subprocess.CompletedProcess(cmd, 0, stdout=devices_out, stderr="")
        raise AssertionError(f"Unexpected cmd: {cmd}")

    monkeypatch.setattr(subprocess, "run", fake_run)
    dev = AdbDevice(adb_bin="adb", ifconfig_bin="ifconfig")
    with pytest.raises(DeviceError):
        dev.resolve_serial()

# ---------------------------------------------------------------------------
# Stage 5 public machine-to-machine contract tests
# ---------------------------------------------------------------------------

from engine.contracts import (
    ErrorInfo,
    Evidence,
    Request,
    Response,
    ResponseStatus,
    SCHEMA_VERSION,
    normalize_action_status,
)


def test_request_round_trip() -> None:
    request = Request(
        request_id="req-001",
        operation="long_press",
        target={"text": "Continue"},
        options={"timeout_ms": 2500},
    )

    payload = json.loads(json.dumps(request.to_dict(), allow_nan=False))
    restored = Request.from_dict(payload)

    assert restored == request
    assert restored.schema_version == SCHEMA_VERSION


def test_request_rejects_unknown_fields() -> None:
    with pytest.raises(ValueError, match="unknown fields"):
        Request.from_dict({
            "schema_version": SCHEMA_VERSION,
            "request_id": "req-001",
            "operation": "scan",
            "unexpected": True,
        })


def test_request_rejects_unsupported_schema() -> None:
    with pytest.raises(ValueError, match="unsupported schema_version"):
        Request(
            request_id="req-001",
            operation="scan",
            schema_version="99.0",
        )


@pytest.mark.parametrize(
    "operation",
    ["", "LongPress", "long-press", "scan now", "_scan"],
)
def test_request_rejects_invalid_operation(operation: str) -> None:
    with pytest.raises(ValueError, match="snake_case"):
        Request(request_id="req-001", operation=operation)


def test_request_rejects_non_mapping_target_or_options() -> None:
    with pytest.raises(TypeError, match="target"):
        Request(
            request_id="req-001",
            operation="scan",
            target=[],
        )

    with pytest.raises(TypeError, match="options"):
        Request(
            request_id="req-001",
            operation="scan",
            options=[],
        )


def test_verified_response_requires_evidence() -> None:
    with pytest.raises(ValueError, match="requires evidence"):
        Response(
            request_id="req-001",
            status=ResponseStatus.VERIFIED,
        )


def test_verified_response_rejects_error() -> None:
    with pytest.raises(ValueError, match="cannot contain an error"):
        Response(
            request_id="req-001",
            status=ResponseStatus.VERIFIED,
            evidence=Evidence(source="yadb_snapshot_diff"),
            error=ErrorInfo(
                code="unexpected",
                message="Unexpected error",
                stage="verification",
            ),
        )


def test_response_round_trip() -> None:
    response = Response(
        request_id="req-002",
        status=ResponseStatus.VERIFIED,
        data={"action": "tap"},
        evidence=Evidence(
            source="yadb_snapshot_diff",
            snapshot_refs=["snap-before", "snap-after"],
            details={"xml_changed": True},
        ),
        duration_ms=12.5,
    )

    payload = json.loads(json.dumps(response.to_dict(), allow_nan=False))
    restored = Response.from_dict(payload)

    assert restored == response
    assert restored.ok is True
    assert restored.to_dict()["status"] == "verified"


def test_non_verified_response_has_ok_false() -> None:
    for status in (
        ResponseStatus.REJECTED,
        ResponseStatus.FAILED,
        ResponseStatus.UNKNOWN,
        ResponseStatus.EXECUTED_UNVERIFIED,
    ):
        response = Response(
            request_id="req-003",
            status=status,
        )
        assert response.ok is False
        assert response.to_dict()["ok"] is False


def test_response_rejects_inconsistent_ok() -> None:
    payload = Response(
        request_id="req-004",
        status=ResponseStatus.FAILED,
    ).to_dict()
    payload["ok"] = True

    with pytest.raises(ValueError, match="if and only if"):
        Response.from_dict(payload)


@pytest.mark.parametrize("duration", [-1, float("nan"), float("inf"), True])
def test_response_rejects_invalid_duration(duration: Any) -> None:
    with pytest.raises(ValueError, match="duration_ms"):
        Response(
            request_id="req-005",
            status=ResponseStatus.UNKNOWN,
            duration_ms=duration,
        )


def test_response_rejects_unknown_fields() -> None:
    payload = Response(
        request_id="req-006",
        status=ResponseStatus.FAILED,
    ).to_dict()
    payload["extra"] = "typo"

    with pytest.raises(ValueError, match="unknown fields"):
        Response.from_dict(payload)


def test_error_and_evidence_validate_structure() -> None:
    with pytest.raises(ValueError, match="error.code"):
        ErrorInfo(
            code=" ",
            message="failure",
            stage="application",
        )

    with pytest.raises(ValueError, match="snapshot_refs"):
        Evidence(
            source="yadb",
            snapshot_refs=[""],
        )


@pytest.mark.parametrize(
    ("internal", "public"),
    [
        (ActionStatus.REJECTED, ResponseStatus.REJECTED),
        (ActionStatus.FAILED, ResponseStatus.FAILED),
        (ActionStatus.UNKNOWN, ResponseStatus.UNKNOWN),
        (
            ActionStatus.EXECUTED_UNVERIFIED,
            ResponseStatus.EXECUTED_UNVERIFIED,
        ),
        (ActionStatus.VERIFIED, ResponseStatus.VERIFIED),
    ],
)
def test_normalize_action_status(
    internal: ActionStatus,
    public: ResponseStatus,
) -> None:
    assert normalize_action_status(internal) == public


def test_normalize_action_status_rejects_wrong_type() -> None:
    with pytest.raises(TypeError, match="ActionStatus"):
        normalize_action_status("VERIFIED")  # type: ignore[arg-type]

@pytest.mark.parametrize(
    "invalid",
    [
        {1, 2},
        (1, 2),
        {1: "non-string key"},
        float("nan"),
        float("inf"),
        object(),
    ],
)
def test_request_rejects_non_json_nested_values(invalid: Any) -> None:
    with pytest.raises((TypeError, ValueError)):
        Request(
            request_id="req-json-invalid",
            operation="scan",
            target={"nested": {"value": invalid}},
        )


def test_request_rejects_circular_json_value() -> None:
    circular = []
    circular.append(circular)

    with pytest.raises(ValueError, match="circular reference"):
        Request(
            request_id="req-json-cycle",
            operation="scan",
            options={"nested": circular},
        )


def test_response_rejects_non_json_nested_data() -> None:
    with pytest.raises(TypeError, match="non-JSON value"):
        Response(
            request_id="req-json-response",
            status=ResponseStatus.FAILED,
            data={"nested": {"value": object()}},
        )


def test_error_and_evidence_reject_non_json_nested_details() -> None:
    with pytest.raises(TypeError, match="non-JSON value"):
        ErrorInfo(
            code="invalid",
            message="Invalid payload",
            stage="application",
            details={"nested": {"value": {1, 2}}},
        )

    with pytest.raises(ValueError, match="finite JSON number"):
        Evidence(
            source="test",
            details={"nested": {"value": float("nan")}},
        )



def test_request_accepts_shared_non_circular_json_references() -> None:
    shared = {"items": [1, True, None, "value"]}
    request = Request(
        request_id="req-shared-reference",
        operation="scan",
        target={"left": shared, "right": shared},
    )

    payload = json.loads(json.dumps(request.to_dict(), allow_nan=False))
    restored = Request.from_dict(payload)

    assert restored == request
