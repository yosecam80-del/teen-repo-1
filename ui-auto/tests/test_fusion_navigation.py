"""Tests for Tree+OCR fusion/dedup, OCR clickability preservation, and smart scroll."""

from __future__ import annotations

from pathlib import Path

from engine.actions import ActionEngine
from engine.contracts import ActionStatus, Bounds, BranchStatus, CommandResult, Node, Provenance, Snapshot
from engine.control_drivers import AdbControlDriver
from engine.device import AdbDevice
from engine.fusion import fuse_nodes
from engine.navigation import choose_scroll_container, find_with_scroll
from engine.observation import ObservationManager
from engine.reasoning import Selector
from engine.yadb import YadbProvider


def test_fusion_dedup_and_preserves_ocr_clickable_none() -> None:
    tree_save = Node(
        node_id="tree_1",
        provenance=Provenance.YADB_TREE,
        bounds=Bounds(100, 200, 300, 280),
        text="",
        resource_id="com.app:id/save",
        clickable=True,
        enabled=True,
    )
    ocr_save = Node(
        node_id="ocr_1",
        provenance=Provenance.OCR_FROM_YADB,
        bounds=Bounds(120, 210, 280, 270),
        text="Lưu",
        clickable=None,
        confidence=0.88,
    )
    ocr_unclickable = Node(
        node_id="ocr_2",
        provenance=Provenance.OCR_FROM_YADB,
        bounds=Bounds(10, 900, 400, 950),
        text="Tiêu đề tĩnh",
        clickable=None,
        confidence=0.92,
    )

    fused = fuse_nodes([tree_save, ocr_save, ocr_unclickable])
    # tree_1 + ocr_save gop thanh 1 fused node, giu ocr_unclickable rieng
    assert len(fused) == 2
    by_id = {n.node_id: n for n in fused}
    assert by_id["fused_1"].provenance == Provenance.FUSED
    assert by_id["fused_1"].text == "Lưu"
    assert by_id["fused_1"].clickable is True
    assert by_id["fused_1"].bounds == Bounds(100, 200, 300, 280)

    assert by_id["ocr_2"].provenance == Provenance.OCR_FROM_YADB
    assert by_id["ocr_2"].clickable is None


def test_choose_scroll_container_picks_largest_not_last() -> None:
    small_popup = Node("t1", Provenance.YADB_TREE, Bounds(0, 0, 200, 200), scrollable=True)
    main_list = Node("t2", Provenance.YADB_TREE, Bounds(0, 200, 1080, 2200), scrollable=True)
    chosen = choose_scroll_container([main_list, small_popup])
    assert chosen is not None
    assert chosen.node_id == "t2"


def test_find_with_scroll_detects_end_of_list(tmp_path: Path) -> None:
    xml_path = tmp_path / "screen.xml"
    xml_path.write_text(
        '<hierarchy><node text="List" scrollable="true" bounds="[0,0][1080,2000]"/></hierarchy>',
        encoding="utf-8",
    )

    class StubObs(ObservationManager):
        def __init__(self) -> None:
            pass

        def capture(self, include_xml: bool = True, include_screenshot: bool = False, timeout: float = 15.0) -> Snapshot:
            return Snapshot(
                snapshot_id="s-same",
                timestamp_ms=1000,
                serial="fake:5555",
                screen_width=1080,
                screen_height=2400,
                orientation=0,
                xml_status=BranchStatus.OK,
                screenshot_status=BranchStatus.SKIPPED,
                xml_path=str(xml_path),
                xml_sha256="same_hash_123",
            )

        def cleanup_snapshot(self, snapshot: Snapshot) -> None:
            return None

    class OkDev(AdbDevice):
        def shell(self, shell_cmd: str, timeout: float = 15.0) -> CommandResult:
            return CommandResult(("adb", "shell", shell_cmd), 0, "", "", 5.0)

    dev = OkDev(serial="fake:5555")
    acts = ActionEngine(YadbProvider(dev), AdbControlDriver(dev))
    from engine.perception import parse_yadb_xml

    out = find_with_scroll(
        obs=StubObs(),
        perceive_fn=lambda s: parse_yadb_xml(s.xml_path or "", s.snapshot_id),
        actions=acts,
        selector=Selector(text="Không tồn tại"),
        max_scrolls=3,
        settle_sec=0.0,
    )
    assert out.found is False
    assert out.stop_reason == "end_of_list"
    assert out.scrolls_performed == 1
