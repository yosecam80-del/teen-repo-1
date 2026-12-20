"""YADB provider strictly scoped to UI Tree, Screenshot, and Unicode Input.

Control actions (tap/long_press/swipe/keyevent) are forbidden here and belong
exclusively to engine/control_drivers.py (UI2 / ADB input).
No silent fallback to uiautomator/screencap is permitted.
"""

from __future__ import annotations

import hashlib
import shlex
from pathlib import Path
from typing import Optional, Tuple

from ...contracts import CommandResult
from ...ports import DevicePort

YADB_REMOTE_BIN = "/data/local/tmp/yadb"
YADB_MAIN_CLASS = "com.ysbing.yadb.Main"


class YadbError(RuntimeError):
    """Raised when YADB preflight or cleanup safety validation fails."""


class YadbProvider:
    def __init__(self, device: DevicePort, remote_bin: str = YADB_REMOTE_BIN) -> None:
        self.device = device
        self.remote_bin = remote_bin

    def resolve_serial(self) -> str:
        return self.device.resolve_serial()

    def _yadb_shell_cmd(self, *args: str) -> str:
        quoted_args = " ".join(shlex.quote(a) for a in args)
        return (
            f"app_process -Djava.class.path={shlex.quote(self.remote_bin)} "
            f"/data/local/tmp {YADB_MAIN_CLASS} {quoted_args}"
        )

    def preflight(self, timeout: float = 10.0) -> CommandResult:
        cmd = f"test -x {shlex.quote(self.remote_bin)} && ls -l {shlex.quote(self.remote_bin)}"
        return self.device.shell(cmd, timeout=timeout)

    def dump_layout(self, remote_xml: str, local_xml: Path, timeout: float = 15.0) -> Tuple[CommandResult, Optional[str]]:
        res = _normalize_yadb_result(
            self.device.shell(
                self._yadb_shell_cmd("-layout", remote_xml),
                timeout=timeout,
            )
        )
        if not res.ok:
            return res, None
        pull_res = self.device.pull(remote_xml, str(local_xml), timeout=timeout)
        if not pull_res.ok or not local_xml.is_file() or local_xml.stat().st_size == 0:
            return pull_res, None
        return res, _sha256_file(local_xml)

    def capture_screenshot(self, remote_png: str, local_png: Path, timeout: float = 15.0) -> Tuple[CommandResult, Optional[str]]:
        res = _normalize_yadb_result(
            self.device.shell(
                self._yadb_shell_cmd("-screenshot", remote_png),
                timeout=timeout,
            )
        )
        if not res.ok:
            return res, None
        pull_res = self.device.pull(remote_png, str(local_png), timeout=timeout)
        if not pull_res.ok or not local_png.is_file() or local_png.stat().st_size == 0:
            return pull_res, None
        return res, _sha256_file(local_png)

    def input_text(self, text: str, timeout: float = 15.0) -> CommandResult:
        """Append Unicode text via YADB -keyboard (v1.1.0+ append semantics)."""
        return self.device.shell(self._yadb_shell_cmd("-keyboard", text), timeout=timeout)

    def clear_text(self, timeout: float = 10.0) -> CommandResult:
        """Clear focused input field via YADB -keyboardClear."""
        return self.device.shell(self._yadb_shell_cmd("-keyboardClear"), timeout=timeout)

    def cleanup_remote_prefix(self, remote_prefix: str, timeout: float = 10.0) -> CommandResult:
        if not remote_prefix.startswith("/data/local/tmp/uiauto_"):
            raise YadbError(f"Refusing to cleanup unsafe remote prefix: {remote_prefix}")
        return self.device.shell(f"rm -f {shlex.quote(remote_prefix)}*", timeout=timeout)


def _normalize_yadb_result(res: CommandResult) -> CommandResult:
    """Treat YADB's in-band fatal exception output as a failed command."""
    if "MainException:" not in res.stdout:
        return res

    if res.returncode != 0:
        return res

    return CommandResult(
        cmd=res.cmd,
        returncode=1,
        stdout=res.stdout,
        stderr=res.stderr,
        duration_ms=res.duration_ms,
        timed_out=res.timed_out,
    )


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()
