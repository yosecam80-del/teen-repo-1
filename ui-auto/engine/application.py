"""Application use cases for ui-auto."""

from __future__ import annotations

from typing import Any, Dict, Protocol

from .contracts import ActionResult
from .flow import (
    FlowRuntimeProtocol,
    load_and_validate_flow,
    run_flow,
)
from .reasoning import Selector


class ApplicationRuntimePort(FlowRuntimeProtocol, Protocol):
    """Runtime capabilities required by the Application layer."""

    def doctor(self) -> Dict[str, Any]: ...

    def scan(
        self,
        enable_ocr: bool = False,
        keep_tmp: bool = False,
    ) -> Dict[str, Any]: ...

    def find(
        self,
        selector: Selector,
        enable_ocr: bool = False,
        max_scrolls: int = 0,
        scroll_dir: str = "down",
    ) -> Dict[str, Any]: ...


class UiAutoApplication:
    """Coordinate user-facing use cases without platform dependencies."""

    def __init__(self, runtime: ApplicationRuntimePort) -> None:
        self.runtime = runtime

    def doctor(self) -> Dict[str, Any]:
        return self.runtime.doctor()

    def scan(
        self,
        enable_ocr: bool = False,
        keep_tmp: bool = False,
    ) -> Dict[str, Any]:
        return self.runtime.scan(
            enable_ocr=enable_ocr,
            keep_tmp=keep_tmp,
        )

    def find(
        self,
        selector: Selector,
        enable_ocr: bool = False,
        max_scrolls: int = 0,
        scroll_dir: str = "down",
    ) -> Dict[str, Any]:
        return self.runtime.find(
            selector,
            enable_ocr=enable_ocr,
            max_scrolls=max_scrolls,
            scroll_dir=scroll_dir,
        )

    def tap_selector(
        self,
        selector: Selector,
        enable_ocr: bool = False,
        max_scrolls: int = 0,
        scroll_dir: str = "down",
        settle_sec: float = 0.4,
    ) -> ActionResult:
        return self.runtime.tap_selector(
            selector,
            enable_ocr=enable_ocr,
            max_scrolls=max_scrolls,
            scroll_dir=scroll_dir,
            settle_sec=settle_sec,
        )

    def type_text(
        self,
        text: str,
        clear_first: bool = False,
        settle_sec: float = 0.4,
    ) -> ActionResult:
        return self.runtime.type_text(
            text,
            clear_first=clear_first,
            settle_sec=settle_sec,
        )

    def long_press(
        self,
        x: int,
        y: int,
        duration_ms: int = 600,
        settle_sec: float = 0.4,
    ) -> ActionResult:
        return self.runtime.long_press(
            x,
        y,
            duration_ms=duration_ms,
            settle_sec=settle_sec,
        )

    def swipe(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        duration_ms: int = 300,
        settle_sec: float = 0.4,
    ) -> ActionResult:
        return self.runtime.swipe(
            x1,
            y1,
            x2,
            y2,
            duration_ms=duration_ms,
            settle_sec=settle_sec,
        )

    def keyevent(
        self,
        key: str,
        settle_sec: float = 0.4,
    ) -> ActionResult:
        return self.runtime.keyevent(
            key,
            settle_sec=settle_sec,
        )

    def wait_for(
        self,
        selector: Selector,
        expect_present: bool = True,
        timeout_sec: float = 5.0,
        poll_sec: float = 0.4,
    ) -> ActionResult:
        return self.runtime.wait_for(
            selector,
            expect_present=expect_present,
            timeout_sec=timeout_sec,
            poll_sec=poll_sec,
        )

    def run_flow_file(self, flow_path: str) -> Dict[str, Any]:
        flow = load_and_validate_flow(flow_path)
        return run_flow(self.runtime, flow)
