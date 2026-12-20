"""Regression tests for YADB in-band fatal error handling."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from engine.adapters.android.yadb import YadbProvider
from engine.contracts import BranchStatus, CommandResult
from engine.observation import ObservationManager


class FakeDevice:
    def __init__(
        self,
        shell_result: CommandResult,
        pull_result: CommandResult | None = None,
        artifact: bytes = b"artifact",
    ) -> None:
        self.shell_result = shell_result
        self.pull_result = pull_result or CommandResult(
            ("adb", "pull"), 0, "", "", 1.0
        )
        self.artifact = artifact
        self.shell_calls = []
        self.pull_calls = []

    def resolve_serial(self) -> str:
        return "fake:5555"

    def shell(self, command: str, timeout: float = 15.0) -> CommandResult:
        self.shell_calls.append((command, timeout))
        return self.shell_result

    def pull(self, remote: str, local: str, timeout: float = 15.0) -> CommandResult:
        self.pull_calls.append((remote, local, timeout))
        if self.pull_result.ok and self.artifact is not None:
            Path(local).write_bytes(self.artifact)
        return self.pull_result


def result(
    returncode: int = 0,
    stdout: str = "",
    stderr: str = "",
) -> CommandResult:
    return CommandResult(("yadb",), returncode, stdout, stderr, 2.0)


@pytest.mark.parametrize(
    ("method", "remote_name"),
    [
        ("dump_layout", "/data/local/tmp/uiauto_test.xml"),
        ("capture_screenshot", "/data/local/tmp/uiauto_test.png"),
    ],
)
def test_successful_yadb_capture_pulls_artifact(
    tmp_path: Path,
    method: str,
    remote_name: str,
) -> None:
    device = FakeDevice(result(stdout="completed"))
    provider = YadbProvider(device)
    local = tmp_path / Path(remote_name).name

    command_result, digest = getattr(provider, method)(remote_name, local)

    assert command_result.ok
    assert digest == hashlib.sha256(b"artifact").hexdigest()
    assert local.read_bytes() == b"artifact"
    assert len(device.pull_calls) == 1


@pytest.mark.parametrize(
    ("method", "remote_name"),
    [
        ("dump_layout", "/data/local/tmp/uiauto_error.xml"),
        ("capture_screenshot", "/data/local/tmp/uiauto_error.png"),
    ],
)
def test_main_exception_with_zero_exit_is_failure_and_skips_pull(
    tmp_path: Path,
    method: str,
    remote_name: str,
) -> None:
    diagnostic = (
        "MainException: java.lang.IllegalStateException: "
        "Cannot call disconnect() while connecting"
    )
    device = FakeDevice(result(returncode=0, stdout=diagnostic))
    provider = YadbProvider(device)
    local = tmp_path / Path(remote_name).name

    command_result, digest = getattr(provider, method)(remote_name, local)

    assert command_result.returncode != 0
    assert not command_result.ok
    assert diagnostic in command_result.stdout
    assert digest is None
    assert device.pull_calls == []
    assert not local.exists()


def test_nonzero_yadb_exit_skips_pull(tmp_path: Path) -> None:
    device = FakeDevice(result(returncode=7, stdout="failed"))
    provider = YadbProvider(device)
    local = tmp_path / "layout.xml"

    command_result, digest = provider.dump_layout(
        "/data/local/tmp/uiauto_error.xml", local
    )

    assert command_result.returncode == 7
    assert digest is None
    assert device.pull_calls == []


def test_pull_failure_returns_failure_without_digest(tmp_path: Path) -> None:
    pull_failure = result(returncode=1, stderr="pull failed")
    device = FakeDevice(result(), pull_result=pull_failure)
    provider = YadbProvider(device)
    local = tmp_path / "layout.xml"

    command_result, digest = provider.dump_layout(
        "/data/local/tmp/uiauto_pull.xml", local
    )

    assert command_result is pull_failure
    assert digest is None


def test_empty_pulled_artifact_has_no_digest(tmp_path: Path) -> None:
    device = FakeDevice(result(), artifact=b"")
    provider = YadbProvider(device)
    local = tmp_path / "layout.xml"

    command_result, digest = provider.dump_layout(
        "/data/local/tmp/uiauto_empty.xml", local
    )

    assert command_result.ok
    assert digest is None
    assert local.exists()
    assert local.stat().st_size == 0


def test_observation_error_preserves_yadb_stdout_diagnostic(
    tmp_path: Path,
) -> None:
    diagnostic = "MainException: java.lang.IllegalStateException"

    class FakeObservation:
        def resolve_serial(self) -> str:
            return "fake:5555"

        def dump_layout(self, remote_xml, local_xml, timeout=15.0):
            return result(stdout=diagnostic), None

        def capture_screenshot(self, remote_png, local_png, timeout=15.0):
            raise AssertionError("screenshot branch should be skipped")

        def cleanup_remote_prefix(self, remote_prefix, timeout=10.0):
            return result()

    snapshot = ObservationManager(
        FakeObservation(),
        tmp_root=tmp_path,
    ).capture(include_xml=True, include_screenshot=False)

    assert snapshot.xml_status == BranchStatus.FAILED
    assert diagnostic in snapshot.errors["xml"]
