"""Core data contracts for ui-auto (YADB observation/input + UI2/ADB control)."""

from __future__ import annotations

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
