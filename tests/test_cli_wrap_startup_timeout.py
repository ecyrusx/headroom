from __future__ import annotations

from pathlib import Path

import pytest

from headroom.cli import wrap as wrap_cli


class _NeverReadyProcess:
    returncode = None

    def __init__(self) -> None:
        self.killed = False

    def poll(self) -> None:
        return None

    def kill(self) -> None:
        self.killed = True


def test_start_proxy_uses_configured_startup_timeout(monkeypatch, tmp_path: Path) -> None:
    proc = _NeverReadyProcess()
    sleep_calls: list[float] = []

    class _Popen:
        def __new__(cls, *args, **kwargs):  # type: ignore[no-untyped-def]
            return proc

    monkeypatch.setattr(wrap_cli.subprocess, "Popen", _Popen)
    monkeypatch.setattr(wrap_cli, "_get_log_path", lambda: tmp_path / "proxy.log")
    monkeypatch.setattr(wrap_cli, "_check_proxy", lambda port: False)
    monkeypatch.setattr(wrap_cli.time, "sleep", sleep_calls.append)

    with pytest.raises(RuntimeError, match="within 3 seconds"):
        wrap_cli._start_proxy(8787, startup_timeout_ms=3000)

    assert proc.killed is True
    assert sleep_calls == [1, 1, 1]
