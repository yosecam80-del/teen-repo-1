"""Core data contracts for ui-auto (YADB observation/input + UI2/ADB control)."""

from __future__ import annotations

import math
import re

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class ActionStatus(str, Enum):
    REJECTED = "REJECTED"
    FAILED = "FAILED"
    UNKNOWN = "UNKNOWN"
    EXECUTED_UNVERIFIED = "EXECUTED_UNVERIFIED"
    VERIFIED = "VERIFIED"


class BranchStatus(str, Enum):
    OK = "OK"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"


class ControlDriverType(str, Enum):
    ADB = "adb"
    UI2 = "ui2"


class Provenance(str, Enum):
    YADB_TREE = "yadb_tree"
    YADB_SCREENSHOT = "yadb_screenshot"
    OCR_FROM_YADB = "ocr_from_yadb"
    TEMPLATE_FROM_YADB = "template_from_yadb"
    FUSED = "fused"


@dataclass(frozen=True)
class CommandResult:
    cmd: Tuple[str, ...]
    returncode: int
    stdout: str
    stderr: str
    duration_ms: float
    timed_out: bool = False

    @property
    def ok(self) -> bool:
        return (not self.timed_out) and self.returncode == 0


@dataclass(frozen=True)
class Bounds:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def width(self) -> int:
        return max(0, self.right - self.left)

    @property
    def height(self) -> int:
        return max(0, self.bottom - self.top)

    @property
    def center(self) -> Tuple[int, int]:
        return ((self.left + self.right) // 2, (self.top + self.bottom) // 2)

    @property
    def is_valid(self) -> bool:
        return self.right > self.left and self.bottom > self.top


@dataclass(frozen=True)
class Node:
    node_id: str
    provenance: Provenance
    bounds: Bounds
    text: str = ""
    content_desc: str = ""
    resource_id: str = ""
    class_name: str = ""
    clickable: Optional[bool] = None
    enabled: Optional[bool] = None
    scrollable: Optional[bool] = None
    confidence: Optional[float] = None
    snapshot_id: str = ""


@dataclass(frozen=True)
class TargetCandidate:
    node: Node
    score: float
    provenance: Provenance
    reason: str = ""


@dataclass(frozen=True)
class Snapshot:
    snapshot_id: str
    timestamp_ms: int
    serial: str
    screen_width: Optional[int]
    screen_height: Optional[int]
    orientation: Optional[int]
    xml_status: BranchStatus
    screenshot_status: BranchStatus
    xml_path: Optional[str] = None
    screenshot_path: Optional[str] = None
    xml_sha256: Optional[str] = None
    screenshot_sha256: Optional[str] = None
    errors: Dict[str, str] = field(default_factory=dict)

    @property
    def is_usable(self) -> bool:
        return self.xml_status == BranchStatus.OK or self.screenshot_status == BranchStatus.OK


@dataclass(frozen=True)
class ActionResult:
    status: ActionStatus
    action: str
    adapter: str
    duration_ms: float
    exit_code: Optional[int] = None
    reason: str = ""
    evidence: Dict[str, Any] = field(default_factory=dict)
    verified_by: Optional[str] = None

    def __post_init__(self) -> None:
        if self.status == ActionStatus.VERIFIED and not self.verified_by:
            raise ValueError("ActionStatus.VERIFIED requires verified_by evidence source")

    @property
    def ok(self) -> bool:
        return self.status == ActionStatus.VERIFIED

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ok": self.ok,
            "status": self.status.value,
            "action": self.action,
            "adapter": self.adapter,
            "duration_ms": round(self.duration_ms, 2),
            "exit_code": self.exit_code,
            "reason": self.reason,
            "verified_by": self.verified_by,
            "evidence": self.evidence,
        }

# ---------------------------------------------------------------------------
# Public machine-to-machine contracts (Stage 5)
# ---------------------------------------------------------------------------

SCHEMA_VERSION = "1.0"


class ResponseStatus(str, Enum):
    REJECTED = "rejected"
    FAILED = "failed"
    UNKNOWN = "unknown"
    EXECUTED_UNVERIFIED = "executed_unverified"
    VERIFIED = "verified"


def _require_nonempty_string(value: Any, field_name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")


def _require_json_value(
    value: Any,
    field_name: str,
    active: Optional[set] = None,
) -> None:
    """Reject values that cannot be represented as strict JSON."""
    if value is None or isinstance(value, (str, bool, int)):
        return

    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(
                f"{field_name} must contain finite JSON number"
            )
        return

    if active is None:
        active = set()

    if isinstance(value, (dict, list)):
        identity = id(value)
        if identity in active:
            raise ValueError(
                f"{field_name} contains circular reference"
            )

        active.add(identity)
        try:
            if isinstance(value, dict):
                for key, item in value.items():
                    if not isinstance(key, str):
                        raise TypeError(
                            f"{field_name} contains non-string JSON object key"
                        )
                    _require_json_value(
                        item,
                        f"{field_name}.{key}",
                        active,
                    )
            else:
                for index, item in enumerate(value):
                    _require_json_value(
                        item,
                        f"{field_name}[{index}]",
                        active,
                    )
        finally:
            active.remove(identity)
        return

    raise TypeError(
        f"{field_name} contains non-JSON value: "
        f"{type(value).__name__}"
    )


def _require_dict(value: Any, field_name: str) -> None:
    if not isinstance(value, dict):
        raise TypeError(f"{field_name} must be a dict")
    _require_json_value(value, field_name)


def _reject_unknown_fields(
    value: Dict[str, Any],
    allowed: set,
    context: str,
) -> None:
    unknown = set(value) - allowed
    if unknown:
        names = ", ".join(sorted(str(item) for item in unknown))
        raise ValueError(f"{context} contains unknown fields: {names}")


def _require_schema_version(value: str) -> None:
    if value != SCHEMA_VERSION:
        raise ValueError(
            f"unsupported schema_version: {value!r}; "
            f"expected {SCHEMA_VERSION!r}"
        )


@dataclass(frozen=True)
class Request:
    request_id: str
    operation: str
    schema_version: str = SCHEMA_VERSION
    target: Optional[Dict[str, Any]] = None
    options: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_schema_version(self.schema_version)
        _require_nonempty_string(self.request_id, "request_id")

        if not isinstance(self.operation, str) or not re.fullmatch(
            r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*",
            self.operation,
        ):
            raise ValueError(
                "operation must use lowercase snake_case"
            )

        if self.target is not None:
            _require_dict(self.target, "target")

        _require_dict(self.options, "options")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "request_id": self.request_id,
            "operation": self.operation,
            "target": self.target,
            "options": self.options,
        }

    @classmethod
    def from_dict(cls, value: Dict[str, Any]) -> "Request":
        _require_dict(value, "request")
        _reject_unknown_fields(
            value,
            {"schema_version", "request_id", "operation", "target", "options"},
            "Request",
        )

        required = {"schema_version", "request_id", "operation"}
        missing = required - set(value)
        if missing:
            raise ValueError(
                "Request missing required fields: "
                + ", ".join(sorted(missing))
            )

        return cls(
            schema_version=value["schema_version"],
            request_id=value["request_id"],
            operation=value["operation"],
            target=value.get("target"),
            options=value.get("options", {}),
        )


@dataclass(frozen=True)
class ErrorInfo:
    code: str
    message: str
    stage: str
    retryable: bool = False
    details: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_nonempty_string(self.code, "error.code")
        _require_nonempty_string(self.message, "error.message")
        _require_nonempty_string(self.stage, "error.stage")

        if not isinstance(self.retryable, bool):
            raise TypeError("error.retryable must be bool")

        _require_dict(self.details, "error.details")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "code": self.code,
            "message": self.message,
            "stage": self.stage,
            "retryable": self.retryable,
            "details": self.details,
        }

    @classmethod
    def from_dict(cls, value: Dict[str, Any]) -> "ErrorInfo":
        _require_dict(value, "error")
        _reject_unknown_fields(
            value,
            {"code", "message", "stage", "retryable", "details"},
            "ErrorInfo",
        )

        required = {"code", "message", "stage"}
        missing = required - set(value)
        if missing:
            raise ValueError(
                "ErrorInfo missing required fields: "
                + ", ".join(sorted(missing))
            )

        return cls(
            code=value["code"],
            message=value["message"],
            stage=value["stage"],
            retryable=value.get("retryable", False),
            details=value.get("details", {}),
        )


@dataclass(frozen=True)
class Evidence:
    source: str
    snapshot_refs: List[str] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_nonempty_string(self.source, "evidence.source")

        if not isinstance(self.snapshot_refs, list):
            raise TypeError("evidence.snapshot_refs must be a list")

        for index, reference in enumerate(self.snapshot_refs):
            _require_nonempty_string(
                reference,
                f"evidence.snapshot_refs[{index}]",
            )

        _require_dict(self.details, "evidence.details")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "snapshot_refs": list(self.snapshot_refs),
            "details": self.details,
        }

    @classmethod
    def from_dict(cls, value: Dict[str, Any]) -> "Evidence":
        _require_dict(value, "evidence")
        _reject_unknown_fields(
            value,
            {"source", "snapshot_refs", "details"},
            "Evidence",
        )

        if "source" not in value:
            raise ValueError("Evidence missing required field: source")

        return cls(
            source=value["source"],
            snapshot_refs=value.get("snapshot_refs", []),
            details=value.get("details", {}),
        )


@dataclass(frozen=True)
class Response:
    request_id: str
    status: ResponseStatus
    schema_version: str = SCHEMA_VERSION
    data: Dict[str, Any] = field(default_factory=dict)
    evidence: Optional[Evidence] = None
    error: Optional[ErrorInfo] = None
    duration_ms: float = 0.0

    def __post_init__(self) -> None:
        _require_schema_version(self.schema_version)
        _require_nonempty_string(self.request_id, "request_id")

        if not isinstance(self.status, ResponseStatus):
            raise TypeError("status must be ResponseStatus")

        _require_dict(self.data, "data")

        if self.evidence is not None and not isinstance(
            self.evidence, Evidence
        ):
            raise TypeError("evidence must be Evidence or None")

        if self.error is not None and not isinstance(
            self.error, ErrorInfo
        ):
            raise TypeError("error must be ErrorInfo or None")

        if (
            isinstance(self.duration_ms, bool)
            or not isinstance(self.duration_ms, (int, float))
            or not math.isfinite(self.duration_ms)
            or self.duration_ms < 0
        ):
            raise ValueError("duration_ms must be a finite non-negative number")

        if self.status == ResponseStatus.VERIFIED:
            if self.evidence is None:
                raise ValueError(
                    "ResponseStatus.VERIFIED requires evidence"
                )
            if self.error is not None:
                raise ValueError(
                    "verified response cannot contain an error"
                )

    @property
    def ok(self) -> bool:
        return self.status == ResponseStatus.VERIFIED

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "request_id": self.request_id,
            "status": self.status.value,
            "ok": self.ok,
            "data": self.data,
            "evidence": (
                self.evidence.to_dict()
                if self.evidence is not None
                else None
            ),
            "error": (
                self.error.to_dict()
                if self.error is not None
                else None
            ),
            "duration_ms": self.duration_ms,
        }

    @classmethod
    def from_dict(cls, value: Dict[str, Any]) -> "Response":
        _require_dict(value, "response")
        _reject_unknown_fields(
            value,
            {
                "schema_version",
                "request_id",
                "status",
                "ok",
                "data",
                "evidence",
                "error",
                "duration_ms",
            },
            "Response",
        )

        required = {
            "schema_version",
            "request_id",
            "status",
            "ok",
            "data",
            "evidence",
            "error",
            "duration_ms",
        }
        missing = required - set(value)
        if missing:
            raise ValueError(
                "Response missing required fields: "
                + ", ".join(sorted(missing))
            )

        if not isinstance(value["ok"], bool):
            raise TypeError("response.ok must be bool")

        try:
            status = ResponseStatus(value["status"])
        except (TypeError, ValueError) as exc:
            raise ValueError(
                f"invalid response status: {value['status']!r}"
            ) from exc

        evidence = (
            Evidence.from_dict(value["evidence"])
            if value["evidence"] is not None
            else None
        )
        error = (
            ErrorInfo.from_dict(value["error"])
            if value["error"] is not None
            else None
        )

        response = cls(
            schema_version=value["schema_version"],
            request_id=value["request_id"],
            status=status,
            data=value["data"],
            evidence=evidence,
            error=error,
            duration_ms=value["duration_ms"],
        )

        if value["ok"] is not response.ok:
            raise ValueError(
                "response.ok must be true if and only if status is verified"
            )

        return response


def normalize_action_status(status: ActionStatus) -> ResponseStatus:
    """Translate internal uppercase ActionStatus to public lowercase status."""
    mapping = {
        ActionStatus.REJECTED: ResponseStatus.REJECTED,
        ActionStatus.FAILED: ResponseStatus.FAILED,
        ActionStatus.UNKNOWN: ResponseStatus.UNKNOWN,
        ActionStatus.EXECUTED_UNVERIFIED: ResponseStatus.EXECUTED_UNVERIFIED,
        ActionStatus.VERIFIED: ResponseStatus.VERIFIED,
    }

    if not isinstance(status, ActionStatus):
        raise TypeError("status must be ActionStatus")

    return mapping[status]
