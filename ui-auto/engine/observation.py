"""Observation session manager built strictly on YADBProvider."""

from __future__ import annotations

import shutil
import struct
import time
import uuid
from pathlib import Path
from typing import Dict, Optional, Tuple

from .contracts import BranchStatus, Snapshot
from .ports import ObservationPort

DEFAULT_TMP_ROOT = Path.home() / "None" / "tmp" / "ui-auto"


class ObservationManager:
    def __init__(self, yadb: ObservationPort, tmp_root: Path = DEFAULT_TMP_ROOT) -> None:
        self.yadb = yadb
        self.tmp_root = tmp_root

    def capture(
        self,
        include_xml: bool = True,
        include_screenshot: bool = True,
        timeout: float = 15.0,
    ) -> Snapshot:
        serial = self.yadb.resolve_serial()
        sid = f"obs-{int(time.time())}-{uuid.uuid4().hex[:8]}"
        ts_ms = int(time.time() * 1000)

        local_dir = self.tmp_root / sid
        local_dir.mkdir(parents=True, exist_ok=True)
        remote_prefix = f"/data/local/tmp/uiauto_{sid}"
        remote_xml = f"{remote_prefix}.xml"
        remote_png = f"{remote_prefix}.png"

        xml_status = BranchStatus.SKIPPED
        png_status = BranchStatus.SKIPPED
        xml_path: Optional[str] = None
        png_path: Optional[str] = None
        xml_sha: Optional[str] = None
        png_sha: Optional[str] = None
        width: Optional[int] = None
        height: Optional[int] = None
        errors: Dict[str, str] = {}

        try:
            if include_xml:
                local_xml = local_dir / "layout.xml"
                res, sha = self.yadb.dump_layout(remote_xml, local_xml, timeout=timeout)
                if res.ok and sha:
                    xml_status = BranchStatus.OK
                    xml_path = str(local_xml)
                    xml_sha = sha
                else:
                    xml_status = BranchStatus.FAILED
                    errors["xml"] = (
                        f"rc={res.returncode} timeout={res.timed_out} "
                        f"stdout={res.stdout.strip()} stderr={res.stderr.strip()}"
                    )

            if include_screenshot:
                local_png = local_dir / "screen.png"
                res, sha = self.yadb.capture_screenshot(remote_png, local_png, timeout=timeout)
                if res.ok and sha:
                    png_status = BranchStatus.OK
                    png_path = str(local_png)
                    png_sha = sha
                    dims = _read_png_dimensions(local_png)
                    if dims:
                        width, height = dims
                else:
                    png_status = BranchStatus.FAILED
                    errors["screenshot"] = (
                        f"rc={res.returncode} timeout={res.timed_out} "
                        f"stdout={res.stdout.strip()} stderr={res.stderr.strip()}"
                    )
        finally:
            self.yadb.cleanup_remote_prefix(remote_prefix, timeout=10.0)

        return Snapshot(
            snapshot_id=sid,
            timestamp_ms=ts_ms,
            serial=serial,
            screen_width=width,
            screen_height=height,
            orientation=None,
            xml_status=xml_status,
            screenshot_status=png_status,
            xml_path=xml_path,
            screenshot_path=png_path,
            xml_sha256=xml_sha,
            screenshot_sha256=png_sha,
            errors=errors,
        )

    def cleanup_snapshot(self, snapshot: Snapshot) -> None:
        local_dir = self.tmp_root / snapshot.snapshot_id
        if local_dir.is_dir():
            shutil.rmtree(local_dir, ignore_errors=True)


def _read_png_dimensions(path: Path) -> Optional[Tuple[int, int]]:
    try:
        with path.open("rb") as fh:
            header = fh.read(24)
        if len(header) < 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
            return None
        w, h = struct.unpack(">II", header[16:24])
        return (w, h)
    except OSError:
        return None
