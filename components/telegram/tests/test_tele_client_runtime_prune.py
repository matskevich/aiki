import os
import time

os.environ.setdefault("TG_API_ID", "1")
os.environ.setdefault("TG_API_HASH", "testhash")

from tganalytics.infra import tele_client


def _make(path, age):
    path.write_bytes(b"x")
    stamp = time.time() - age
    os.utime(path, (stamp, stamp))


def test_prune_removes_dead_old_copies_only(tmp_path):
    dead = 2**22 + 12345  # above default pid_max, never alive
    live = os.getppid()
    _make(tmp_path / f"ro__d__pid{dead}.session", 3600)
    _make(tmp_path / f"ro__d__pid{dead}.session-journal", 3600)
    _make(tmp_path / f"ro__d__pid{live}.session", 3600)
    _make(tmp_path / f"ro__d__pid{dead + 1}.session", 5)
    _make(tmp_path / "base.session", 3600)
    assert tele_client._prune_dead_runtime_copies(tmp_path) == 2
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(
        ["base.session", f"ro__d__pid{live}.session", f"ro__d__pid{dead + 1}.session"])


def test_prune_missing_dir_is_noop(tmp_path):
    assert tele_client._prune_dead_runtime_copies(tmp_path / "absent") == 0
