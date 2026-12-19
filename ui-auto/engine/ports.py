"""Platform-neutral capability protocols consumed by the engine."""

from __future__ import annotations

from pathlib import Path
from typing import Optional, Protocol, Tuple, runtime_checkable

from .contracts import CommandResult


@runtime_checkable
class DevicePort(Protocol):
    """Low-level device communication required by platform adapters."""

    def resolve_serial(self) -> str: ...
    def shell(self, shell_cmd: str, timeout: float = 15.0) -> CommandResult: ...
    def pull(self, remote_path: str, local_path: str, timeout: float = 15.0) -> CommandResult: ...


@runtime_checkable
class ObservationPort(Protocol):
    """Observation capabilities consumed by ObservationManager."""

    def resolve_serial(self) -> str: ...

    def dump_layout(
        self,
        remote_xml: str,
        local_xml: Path,
        timeout: float = 15.0,
    ) -> Tuple[CommandResult, Optional[str]]: ...

    def capture_screenshot(
        self,
        remote_png: str,
        local_png: Path,
        timeout: float = 15.0,
    ) -> Tuple[CommandResult, Optional[str]]: ...

    def cleanup_remote_prefix(
        self,
        remote_prefix: str,
        timeout: float = 10.0,
    ) -> CommandResult: ...


@runtime_checkable
class TextInputPort(Protocol):
    """Text input capabilities consumed by ActionEngine."""

    def input_text(self, text: str, timeout: float = 15.0) -> CommandResult: ...
    def clear_text(self, timeout: float = 10.0) -> CommandResult: ...


@runtime_checkable
class ControlPort(Protocol):
    """Touch and key dispatch capabilities consumed by ActionEngine."""

    name: str

    def tap(self, x: int, y: int, timeout: float = 10.0) -> CommandResult: ...

    def long_press(
        self,
        x: int,
        y: int,
        duration_ms: int = 600,
        timeout: float = 15.0,
    ) -> CommandResult: ...

    def swipe(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration_ms: int = 300,
        timeout: float = 15.0,
    ) -> CommandResult: ...

    def keyevent(self, key: str, timeout: float = 10.0) -> CommandResult: ...
