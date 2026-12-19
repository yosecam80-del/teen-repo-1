"""Perception layer: XML parser, OCR, and Template Matching over YADB snapshots.

OCR and Template Matching only analyze screenshots produced by YADB and never
assume clickability (clickable=None).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

from lxml import etree

from .contracts import Bounds, BranchStatus, Node, Provenance, Snapshot

_BOUNDS_RE = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")


def parse_bounds(raw: str) -> Optional[Bounds]:
    m = _BOUNDS_RE.fullmatch(raw.strip())
    if not m:
        return None
    b = Bounds(int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4)))
    return b if b.is_valid else None


def _parse_bool(raw: Optional[str]) -> Optional[bool]:
    if raw is None:
        return None
    val = raw.strip().lower()
    if val == "true":
        return True
    if val == "false":
        return False
    return None


def parse_yadb_xml(xml_path: str, snapshot_id: str) -> List[Node]:
    path = Path(xml_path)
    if not path.is_file():
        return []
    parser = etree.XMLParser(recover=False, resolve_entities=False)
    tree = etree.parse(str(path), parser)
    root = tree.getroot()
    nodes: List[Node] = []
    idx = 0
    for elem in root.iter():
        if elem.tag != "node":
            continue
        bounds = parse_bounds(elem.attrib.get("bounds", ""))
        if bounds is None:
            continue
        idx += 1
        nodes.append(
            Node(
                node_id=f"tree_{idx}",
                provenance=Provenance.YADB_TREE,
                bounds=bounds,
                text=elem.attrib.get("text", ""),
                content_desc=elem.attrib.get("content-desc", ""),
                resource_id=elem.attrib.get("resource-id", ""),
                class_name=elem.attrib.get("class", ""),
                clickable=_parse_bool(elem.attrib.get("clickable")),
                enabled=_parse_bool(elem.attrib.get("enabled")),
                scrollable=_parse_bool(elem.attrib.get("scrollable")),
                confidence=1.0,
                snapshot_id=snapshot_id,
            )
        )
    return nodes


def run_ocr_on_yadb_screenshot(
    screenshot_path: str,
    snapshot_id: str,
    lang: str = "vie+eng",
    min_conf: float = 40.0,
) -> List[Node]:
    path = Path(screenshot_path)
    if not path.is_file():
        return []
    import cv2
    import pytesseract

    img = cv2.imread(str(path))
    if img is None:
        return []
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    data = pytesseract.image_to_data(
        gray,
        lang=lang,
        config="--oem 1 --psm 11",
        output_type=pytesseract.Output.DICT,
    )
    nodes: List[Node] = []
    n = len(data.get("text", []))
    idx = 0
    for i in range(n):
        text = (data["text"][i] or "").strip()
        if not text:
            continue
        try:
            conf = float(data["conf"][i])
        except (ValueError, TypeError):
            continue
        if conf < min_conf:
            continue
        x = int(data["left"][i])
        y = int(data["top"][i])
        w = int(data["width"][i])
        h = int(data["height"][i])
        bounds = Bounds(x, y, x + w, y + h)
        if not bounds.is_valid:
            continue
        idx += 1
        nodes.append(
            Node(
                node_id=f"ocr_{idx}",
                provenance=Provenance.OCR_FROM_YADB,
                bounds=bounds,
                text=text,
                clickable=None,
                enabled=None,
                scrollable=None,
                confidence=round(conf / 100.0, 4),
                snapshot_id=snapshot_id,
            )
        )
    return nodes


def match_template_on_yadb_screenshot(
    screenshot_path: str,
    template_path: str,
    snapshot_id: str,
    threshold: float = 0.85,
) -> List[Node]:
    sp = Path(screenshot_path)
    tp = Path(template_path)
    if not sp.is_file() or not tp.is_file():
        return []
    import cv2
    import numpy as np

    screen = cv2.imread(str(sp), cv2.IMREAD_GRAYSCALE)
    tmpl = cv2.imread(str(tp), cv2.IMREAD_GRAYSCALE)
    if screen is None or tmpl is None:
        return []
    th, tw = tmpl.shape[:2]
    sh, sw = screen.shape[:2]
    if th > sh or tw > sw:
        return []
    res = cv2.matchTemplate(screen, tmpl, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(res)
    if float(max_val) < threshold:
        return []
    x, y = int(max_loc[0]), int(max_loc[1])
    bounds = Bounds(x, y, x + int(tw), y + int(th))
    if not bounds.is_valid:
        return []
    _ = np  # explicit dependency check
    return [
        Node(
            node_id="tmpl_1",
            provenance=Provenance.TEMPLATE_FROM_YADB,
            bounds=bounds,
            text=tp.name,
            clickable=None,
            enabled=None,
            scrollable=None,
            confidence=round(float(max_val), 4),
            snapshot_id=snapshot_id,
        )
    ]


def perceive_snapshot(
    snapshot: Snapshot,
    enable_ocr: bool = False,
    template_path: Optional[str] = None,
) -> List[Node]:
    nodes: List[Node] = []
    if snapshot.xml_status == BranchStatus.OK and snapshot.xml_path:
        nodes.extend(parse_yadb_xml(snapshot.xml_path, snapshot.snapshot_id))
    if enable_ocr and snapshot.screenshot_status == BranchStatus.OK and snapshot.screenshot_path:
        nodes.extend(run_ocr_on_yadb_screenshot(snapshot.screenshot_path, snapshot.snapshot_id))
    if template_path and snapshot.screenshot_status == BranchStatus.OK and snapshot.screenshot_path:
        nodes.extend(
            match_template_on_yadb_screenshot(snapshot.screenshot_path, template_path, snapshot.snapshot_id)
        )
    return nodes
