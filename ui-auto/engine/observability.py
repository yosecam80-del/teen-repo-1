"""Lightweight request lifecycle observability."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Optional, TextIO


_ALLOWED_METADATA = {
    "operation",
    "status",
    "stage",
    "error_code",
    "exit_code",
}

_LEVELS = {
    "off": 0,
    "error": 1,
    "info": 2,
}


@dataclass(frozen=True)
class ObservabilityEvent:
    event_name: str
    request_id: str
    timestamp: str
    severity: str
    duration_ms: Optional[float]
    metadata: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class StderrEventLogger:
    """Best-effort JSON event writer. Logging failures never escape."""

    def __init__(
        self,
        level: Optional[str] = None,
        stream: Optional[TextIO] = None,
    ) -> None:
        selected = (level or os.environ.get("UI_AUTO_LOG_LEVEL", "info")).lower()
        self.level = selected if selected in _LEVELS else "off"
        self.stream = stream if stream is not None else sys.stderr

    @property
    def enabled(self) -> bool:
        return self.level != "off"

    def emit(
        self,
        event_name: str,
        request_id: str,
        severity: str = "info",
        duration_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        if not self.enabled:
            return

        severity = severity if severity in {"info", "error"} else "info"
        if _LEVELS[severity] > _LEVELS[self.level]:
            return

        safe_metadata = {
            key: value
            for key, value in (metadata or {}).items()
            if key in _ALLOWED_METADATA
            and isinstance(value, (str, int, float, bool, type(None)))
        }

        event = ObservabilityEvent(
            event_name=event_name,
            request_id=request_id,
            timestamp=datetime.now(timezone.utc).isoformat(
                timespec="milliseconds"
            ).replace("+00:00", "Z"),
            severity=severity,
            duration_ms=duration_ms,
            metadata=safe_metadata,
        )

        try:
            self.stream.write(
                json.dumps(
                    event.to_dict(),
                    ensure_ascii=False,
                    separators=(",", ":"),
                    allow_nan=False,
                ) + "\n"
            )
            self.stream.flush()
        except Exception:
            # Observability is never allowed to change task semantics.
            return
