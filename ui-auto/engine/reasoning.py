"""Reasoning layer: multi-attribute selector, staleness check, and ambiguity rejection."""

from __future__ import annotations

import re
import time
import unicodedata
from dataclasses import dataclass
from typing import List, Optional, Sequence

from .contracts import Node, Snapshot, TargetCandidate


@dataclass(frozen=True)
class Selector:
    text: Optional[str] = None
    exact: bool = False
    regex: Optional[str] = None
    resource_id: Optional[str] = None
    content_desc: Optional[str] = None
    require_clickable: bool = False
    require_enabled: bool = False


@dataclass(frozen=True)
class SelectionResult:
    selected: Optional[TargetCandidate]
    candidates: List[TargetCandidate]
    ambiguous: bool = False
    reason: str = ""


def normalize_text(value: str) -> str:
    nfkd = unicodedata.normalize("NFKD", value)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return " ".join(stripped.lower().replace("đ", "d").split())


def is_snapshot_stale(snapshot: Snapshot, max_age_ms: int = 5000, now_ms: Optional[int] = None) -> bool:
    current = now_ms if now_ms is not None else int(time.time() * 1000)
    return (current - snapshot.timestamp_ms) > max_age_ms


def select_target(
    nodes: Sequence[Node],
    selector: Selector,
    ambiguity_margin: float = 0.05,
) -> SelectionResult:
    regex_pat = re.compile(selector.regex) if selector.regex else None
    candidates: List[TargetCandidate] = []

    for node in nodes:
        if selector.require_clickable and node.clickable is not True:
            continue
        if selector.require_enabled and node.enabled is not True:
            continue
        if selector.resource_id and node.resource_id != selector.resource_id:
            continue
        if selector.content_desc and selector.content_desc not in node.content_desc:
            continue

        score = 0.0
        reasons: List[str] = []

        if selector.text is not None:
            hay_raw = node.text or node.content_desc
            if not hay_raw:
                continue
            if selector.exact:
                if hay_raw != selector.text:
                    continue
                score += 1.0
                reasons.append("exact_text")
            else:
                needle = normalize_text(selector.text)
                hay = normalize_text(hay_raw)
                if needle == hay:
                    score += 0.95
                    reasons.append("norm_exact")
                elif needle in hay:
                    score += 0.80
                    reasons.append("norm_contains")
                else:
                    continue

        if regex_pat is not None:
            hay_raw = node.text or node.content_desc
            if not regex_pat.search(hay_raw):
                continue
            score += 0.90
            reasons.append("regex")

        if selector.resource_id:
            score += 0.50
            reasons.append("resource_id")
        if selector.content_desc:
            score += 0.40
            reasons.append("content_desc")

        if score <= 0.0:
            continue

        conf = node.confidence if node.confidence is not None else 0.5
        final_score = round(score * conf, 4)
        candidates.append(
            TargetCandidate(
                node=node,
                score=final_score,
                provenance=node.provenance,
                reason=",".join(reasons),
            )
        )

    if not candidates:
        return SelectionResult(selected=None, candidates=[], ambiguous=False, reason="no_match")

    candidates.sort(key=lambda c: c.score, reverse=True)
    if len(candidates) >= 2 and (candidates[0].score - candidates[1].score) <= ambiguity_margin:
        return SelectionResult(
            selected=None,
            candidates=candidates,
            ambiguous=True,
            reason=f"ambiguous_candidates({len(candidates)})",
        )

    return SelectionResult(selected=candidates[0], candidates=candidates, ambiguous=False, reason="matched")
