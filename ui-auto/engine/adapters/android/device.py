"""Explicit ADB device communication with strict exit-code propagation."""

from __future__ import annotations

import ipaddress
import re
import subprocess
import time
from typing import List, Optional, Sequence

from ...contracts import CommandResult

ADB_FIXED_TCP_PORT = 5555
_IFACE_HEADER_RE = re.compile(r"^([A-Za-z0-9_.:-]+):\s")
_INET_ADDR_RE = re.compile(r"\binet(?:\s+addr:|\s+)(\d{1,3}(?:\.\d{1,3}){3})\b")


class DeviceError(RuntimeError):
    """Raised when ADB device selection or execution fails."""


def parse_wlan0_ipv4(ifconfig_output: str) -> Optional[str]:
    """Extract the IPv4 address bound to interface wlan0 from ifconfig output."""
    in_wlan0 = False
    for raw_line in ifconfig_output.splitlines():
        if not raw_line.strip():
            in_wlan0 = False
            continue
        header_match = _IFACE_HEADER_RE.match(raw_line)
        if header_match and not raw_line[0].isspace():
            iface = header_match.group(1)
            in_wlan0 = iface == "wlan0"
            continue
        if in_wlan0:
            addr_match = _INET_ADDR_RE.search(raw_line)
            if addr_match:
                candidate = addr_match.group(1)
                try:
                    ip_obj = ipaddress.IPv4Address(candidate)
                except ValueError:
                    continue
                if ip_obj.is_global or ip_obj.is_private:
                    return str(ip_obj)
    return None


class AdbDevice:
    def __init__(
        self,
        serial: Optional[str] = None,
        adb_bin: str = "adb",
        ifconfig_bin: str = "ifconfig",
        tcp_port: int = ADB_FIXED_TCP_PORT,
    ) -> None:
        self.adb_bin = adb_bin
        self.ifconfig_bin = ifconfig_bin
        self.tcp_port = int(tcp_port)
        self.serial = serial

    def _base_cmd(self) -> List[str]:
        cmd = [self.adb_bin]
        if self.serial:
            cmd.extend(["-s", self.serial])
        return cmd

    def run(self, args: Sequence[str], timeout: float = 15.0) -> CommandResult:
        cmd = tuple(self._base_cmd() + list(args))
        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
            dt = (time.monotonic() - t0) * 1000.0
            return CommandResult(
                cmd=cmd,
                returncode=proc.returncode,
                stdout=proc.stdout,
                stderr=proc.stderr,
                duration_ms=dt,
                timed_out=False,
            )
        except subprocess.TimeoutExpired as exc:
            dt = (time.monotonic() - t0) * 1000.0
            return CommandResult(
                cmd=cmd,
                returncode=-1,
                stdout=(exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")),
                stderr=(exc.stderr.decode("utf-8", "replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "timeout")),
                duration_ms=dt,
                timed_out=True,
            )

    def shell(self, shell_cmd: str, timeout: float = 15.0) -> CommandResult:
        return self.run(["shell", shell_cmd], timeout=timeout)

    def pull(self, remote_path: str, local_path: str, timeout: float = 15.0) -> CommandResult:
        return self.run(["pull", remote_path, local_path], timeout=timeout)

    def list_online_serials(self, timeout: float = 10.0) -> List[str]:
        proc = subprocess.run(
            [self.adb_bin, "devices"],
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        if proc.returncode != 0:
            raise DeviceError(f"adb devices failed (rc={proc.returncode}): {proc.stderr.strip()}")
        serials: List[str] = []
        for line in proc.stdout.splitlines()[1:]:
            parts = line.strip().split()
            if len(parts) >= 2 and parts[1] == "device":
                serials.append(parts[0])
        return serials

    def detect_wlan0_endpoint(self, timeout: float = 10.0) -> str:
        """Resolve dynamic wlan0 IPv4 and attach fixed ADB TCP port (5555)."""
        try:
            proc = subprocess.run(
                [self.ifconfig_bin],
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
        except OSError as exc:
            raise DeviceError(f"Failed to run {self.ifconfig_bin}: {exc}") from exc
        if proc.returncode != 0:
            raise DeviceError(f"{self.ifconfig_bin} failed (rc={proc.returncode}): {proc.stderr.strip()}")
        ip = parse_wlan0_ipv4(proc.stdout)
        if not ip:
            raise DeviceError("Unable to detect dynamic IPv4 address for interface wlan0")
        return f"{ip}:{self.tcp_port}"

    def resolve_serial(self) -> str:
        if self.serial:
            return self.serial
        target = self.detect_wlan0_endpoint()
        serials = self.list_online_serials()
        if target not in serials:
            raise DeviceError(
                f"Target ADB endpoint {target} is not online in 'adb devices' (online={serials})"
            )
        self.serial = target
        return self.serial
