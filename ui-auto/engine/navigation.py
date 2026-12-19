"""Smart scroll helper: selects scrollable container by evidence, swipes via
ActionEngine (UI2/ADB), and re-observes via ObservationManager (YADB).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, List, Optional, Sequence

from .actions import ActionEngine
from .contracts import ActionStatus, Node, Snapshot
from .observation import ObservationManager
from .reasoning import Selector, SelectionResult, select_target


@dataclass(frozen=True)
class ScrollOutcome:
    found: bool
    stop_reason: str
    scrolls_performed: int
    selection: Optional[SelectionResult] = None
    last_snapshot: Optional[Snapshot] = None


def choose_scroll_container(
    nodes: Sequence[Node],
    resource_id: Optional[str] = None,
) -> Optional[Node]:
    scrollables = [n for n in nodes if n.scrollable is True and n.bounds.is_valid]
    if not scrollables:
        return None
    if resource_id:
        for n in scrollables:
            if n.resource_id == resource_id:
                return n
    # Chon container hop le co dien tich lon nhat (khong chon cung scrollables[-1])
    return max(scrollables, key=lambda n: n.bounds.width * n.bounds.height)


def compute_vertical_swipe(container: Node, direction: str = "down") -> tuple[int, int, int, int]:
    b = container.bounds
    cx, _ = b.center
    top_y = b.top + max(10, int(b.height * 0.20))
    bot_y = b.bottom - max(10, int(b.height * 0.20))
    if bot_y <= top_y:
        top_y, bot_y = b.top + 5, max(b.top + 6, b.bottom - 5)
    if direction == "up":
        return (cx, top_y, cx, bot_y)
    # Mac dinh cuon xuong (down) -> keo tu duoi len tren
    return (cx, bot_y, cx, top_y)


def find_with_scroll(
    obs: ObservationManager,
    perceive_fn: Callable[[Snapshot], List[Node]],
    actions: ActionEngine,
    selector: Selector,
    max_scrolls: int = 4,
    direction: str = "down",
    container_resource_id: Optional[str] = None,
    settle_sec: float = 0.4,
) -> ScrollOutcome:
    scrolls_done = 0
    current_snap: Optional[Snapshot] = None

    for step in range(max_scrolls + 1):
        snap = obs.capture(include_xml=True, include_screenshot=False)
        if current_snap is not None:
            obs.cleanup_snapshot(current_snap)
        current_snap = snap

        if not snap.is_usable:
            obs.cleanup_snapshot(current_snap)
            return ScrollOutcome(
                found=False,
                stop_reason="snapshot_unusable",
                scrolls_performed=scrolls_done,
                selection=None,
                last_snapshot=None,
            )

        nodes = perceive_fn(snap)
        sel = select_target(nodes, selector)
        if sel.selected is not None or sel.ambiguous:
            obs.cleanup_snapshot(current_snap)
            return ScrollOutcome(
                found=sel.selected is not None,
                stop_reason="matched" if sel.selected is not None else sel.reason,
                scrolls_performed=scrolls_done,
                selection=sel,
                last_snapshot=None,
            )

        if step >= max_scrolls:
            obs.cleanup_snapshot(current_snap)
            return ScrollOutcome(
                found=False,
                stop_reason="max_scrolls_reached",
                scrolls_performed=scrolls_done,
                selection=sel,
                last_snapshot=None,
            )

        container = choose_scroll_container(nodes, resource_id=container_resource_id)
        if container is None:
            obs.cleanup_snapshot(current_snap)
            return ScrollOutcome(
                found=False,
                stop_reason="no_scrollable_container",
                scrolls_performed=scrolls_done,
                selection=sel,
                last_snapshot=None,
            )

        prev_xml_sha = snap.xml_sha256
        x1, y1, x2, y2 = compute_vertical_swipe(container, direction=direction)
        swipe_res = actions.swipe(x1, y1, x2, y2)
        if swipe_res.status != ActionStatus.EXECUTED_UNVERIFIED:
            obs.cleanup_snapshot(current_snap)
            return ScrollOutcome(
                found=False,
                stop_reason=f"swipe_{swipe_res.status.value.lower()}",
                scrolls_performed=scrolls_done,
                selection=sel,
                last_snapshot=None,
            )

        scrolls_done += 1
        time.sleep(settle_sec)

        after_snap = obs.capture(include_xml=True, include_screenshot=False)
        obs.cleanup_snapshot(current_snap)
        current_snap = after_snap

        if not after_snap.is_usable:
            obs.cleanup_snapshot(current_snap)
            return ScrollOutcome(
                found=False,
                stop_reason="post_swipe_snapshot_unusable",
                scrolls_performed=scrolls_done,
                selection=sel,
                last_snapshot=None,
            )

        if prev_xml_sha and after_snap.xml_sha256 and prev_xml_sha == after_snap.xml_sha256:
            obs.cleanup_snapshot(current_snap)
            return ScrollOutcome(
                found=False,
                stop_reason="end_of_list",
                scrolls_performed=scrolls_done,
                selection=sel,
                last_snapshot=None,
            )

    if current_snap is not None:
        obs.cleanup_snapshot(current_snap)
    return ScrollOutcome(found=False, stop_reason="max_scrolls_reached", scrolls_performed=scrolls_done)
