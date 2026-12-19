"""Runtime dependency-injection and platform-boundary tests."""

from __future__ import annotations

import ast
from pathlib import Path

from engine.contracts import ActionStatus, CommandResult
from engine.runtime import UiAutoRuntime


class FakeObservation:
    def resolve_serial(self) -> str:
        return "fake:5555"


class FakeTextInput:
    def input_text(self, text: str, timeout: float = 15.0) -> CommandResult:
        return CommandResult(("fake", "input", text), 0, "", "", 1.0)

    def clear_text(self, timeout: float = 10.0) -> CommandResult:
        return CommandResult(("fake", "clear"), 0, "", "", 1.0)


class FakeControl:
    name = "fake-control"

    def __init__(self) -> None:
        self.calls = []

    def tap(self, x: int, y: int, timeout: float = 10.0) -> CommandResult:
        self.calls.append(("tap", x, y))
        return CommandResult(("fake", "tap"), 0, "", "", 1.0)

    def long_press(
        self, x: int, y: int, duration_ms: int = 600, timeout: float = 15.0
    ) -> CommandResult:
        self.calls.append(("long_press", x, y, duration_ms))
        return CommandResult(("fake", "long_press"), 0, "", "", 1.0)

    def swipe(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration_ms: int = 300,
        timeout: float = 15.0,
    ) -> CommandResult:
        self.calls.append(("swipe", x1, y1, x2, y2, duration_ms))
        return CommandResult(("fake", "swipe"), 0, "", "", 1.0)

    def keyevent(self, key: str, timeout: float = 10.0) -> CommandResult:
        self.calls.append(("keyevent", key))
        return CommandResult(("fake", "keyevent", key), 0, "", "", 1.0)


def test_runtime_uses_injected_ports_without_android_device() -> None:
    control = FakeControl()
    diagnostic_result = {"ok": True, "platform": "fake"}

    runtime = UiAutoRuntime(
        observation=FakeObservation(),
        text_input=FakeTextInput(),
        control_driver=control,
        diagnostics=lambda: diagnostic_result,
    )

    result = runtime.actions.keyevent("BACK")

    assert result.status == ActionStatus.EXECUTED_UNVERIFIED
    assert result.adapter == "fake-control"
    assert control.calls == [("keyevent", "BACK")]
    assert runtime.doctor() == diagnostic_result


def test_runtime_source_has_no_android_or_compatibility_imports() -> None:
    source_path = Path(__file__).resolve().parents[1] / "engine" / "runtime.py"
    tree = ast.parse(source_path.read_text(encoding="utf-8"))

    forbidden = {
        "device",
        "yadb",
        "control_drivers",
        "adapters",
    }

    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.rsplit(".", 1)[-1])
        elif isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[-1] for alias in node.names)

    assert imported.isdisjoint(forbidden), sorted(imported)
