"""Fusion & deduplication between YADB XML tree nodes and YADB-screenshot OCR/Template nodes.

Preserves YADB_TREE coordinates/clickability when matched; keeps standalone
OCR/Template nodes with clickable=None (never assumes clickability).
"""

from __future__ import annotations

from typing import List, Sequence

from .contracts import Bounds, Node, Provenance


def compute_iou(a: Bounds, b: Bounds) -> float:
    if not a.is_valid or not b.is_valid:
        return 0.0
    inter_left = max(a.left, b.left)
    inter_top = max(a.top, b.top)
    inter_right = min(a.right, b.right)
    inter_bottom = min(a.bottom, b.bottom)
    if inter_right <= inter_left or inter_bottom <= inter_top:
        return 0.0
    inter_area = float((inter_right - inter_left) * (inter_bottom - inter_top))
    union_area = float(a.width * a.height + b.width * b.height) - inter_area
    if union_area <= 0.0:
        return 0.0
    return inter_area / union_area


def _contains_center(container: Bounds, inner: Bounds) -> bool:
    if not container.is_valid or not inner.is_valid:
        return False
    cx, cy = inner.center
    return container.left <= cx <= container.right and container.top <= cy <= container.bottom


def fuse_nodes(
    nodes: Sequence[Node],
    iou_threshold: float = 0.25,
) -> List[Node]:
    tree_nodes: List[Node] = [n for n in nodes if n.provenance == Provenance.YADB_TREE]
    aux_nodes: List[Node] = [n for n in nodes if n.provenance != Provenance.YADB_TREE]
    other_nodes: List[Node] = []

    matched_aux_indices = set()
    fused_tree_nodes: List[Node] = []

    for t_idx, t_node in enumerate(tree_nodes):
        best_aux_idx = -1
        best_iou = 0.0
        for a_idx, a_node in enumerate(aux_nodes):
            if a_idx in matched_aux_indices:
                continue
            iou = compute_iou(t_node.bounds, a_node.bounds)
            contained = _contains_center(t_node.bounds, a_node.bounds)
            if iou >= iou_threshold or contained:
                eff = max(iou, 0.35 if contained else 0.0)
                if eff > best_iou:
                    best_iou = eff
                    best_aux_idx = a_idx

        if best_aux_idx >= 0:
            matched_aux_indices.add(best_aux_idx)
            a_node = aux_nodes[best_aux_idx]
            merged_text = t_node.text or a_node.text
            merged_desc = t_node.content_desc or (a_node.text if not t_node.text else "")
            t_conf = t_node.confidence if t_node.confidence is not None else 1.0
            a_conf = a_node.confidence if a_node.confidence is not None else 0.5
            fused_conf = round(min(1.0, max(t_conf, 0.75 * t_conf + 0.25 * a_conf)), 4)
            fused_tree_nodes.append(
                Node(
                    node_id=f"fused_{t_idx + 1}",
                    provenance=Provenance.FUSED,
                    bounds=t_node.bounds,
                    text=merged_text,
                    content_desc=merged_desc,
                    resource_id=t_node.resource_id,
                    class_name=t_node.class_name,
                    clickable=t_node.clickable,
                    enabled=t_node.enabled,
                    scrollable=t_node.scrollable,
                    confidence=fused_conf,
                    snapshot_id=t_node.snapshot_id,
                )
            )
        else:
            fused_tree_nodes.append(t_node)

    unmatched_aux: List[Node] = []
    for a_idx, a_node in enumerate(aux_nodes):
        if a_idx not in matched_aux_indices:
            # Giu nguyen provenance va clickable=None cho node OCR/Template doc lap
            unmatched_aux.append(
                Node(
                    node_id=a_node.node_id,
                    provenance=a_node.provenance,
                    bounds=a_node.bounds,
                    text=a_node.text,
                    content_desc=a_node.content_desc,
                    resource_id=a_node.resource_id,
                    class_name=a_node.class_name,
                    clickable=None,
                    enabled=None,
                    scrollable=None,
                    confidence=a_node.confidence,
                    snapshot_id=a_node.snapshot_id,
                )
            )

    return fused_tree_nodes + unmatched_aux + other_nodes
