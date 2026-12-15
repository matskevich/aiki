import importlib.util
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    sys.path.insert(0, str(ROOT / "scripts"))
    spec = importlib.util.spec_from_file_location(name, ROOT / f"scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


prune_mod = _load("prune_runtime_sessions")
watch_mod = _load("hub_shadow_watch")


def _touch(path, age):
    path.write_bytes(b"x")
    ts = time.time() - age
    os.utime(path, (ts, ts))


def test_prune_keeps_live_fresh_open_and_sources(tmp_path):
    profile = tmp_path / "read_mcp"
    profile.mkdir()
    dead = profile / "acc__abc__pid111.session"
    dead_j = profile / "acc__abc__pid111.session-journal"
    alive = profile / "acc__abc__pid222.session"
    fresh = profile / "acc__abc__pid333.session"
    held = profile / "acc__abc__pid444.session"
    source = profile / "acc.session"
    for p in (dead, dead_j, alive, held, source):
        _touch(p, 3600)
    _touch(fresh, 10)
    report = prune_mod.prune(
        tmp_path, min_age=600, alive=lambda pid: pid == 222,
        held={os.path.join(str(tmp_path.resolve()), "read_mcp", held.name)},
    )
    assert report["removed"] == 2
    assert not dead.exists() and not dead_j.exists()
    assert alive.exists() and fresh.exists() and held.exists() and source.exists()
    assert report["kept_alive_pid"] == 1 and report["kept_fresh"] == 1
    assert report["kept_open"] == 1


def test_prune_dry_run_deletes_nothing(tmp_path):
    profile = tmp_path / "p"
    profile.mkdir()
    dead = profile / "a__b__pid9.session"
    _touch(dead, 3600)
    report = prune_mod.prune(tmp_path, apply=False, alive=lambda pid: False, held=set())
    assert report["removed"] == 1 and dead.exists()


def test_count_new_copies_only_session_files_after_since(tmp_path):
    profile = tmp_path / "care_read"
    profile.mkdir()
    _touch(profile / "a__b__pid1.session", 10)
    _touch(profile / "a__b__pid1.session-journal", 10)
    _touch(profile / "a__b__pid2.session", 7200)
    _touch(profile / "a.session", 10)
    assert watch_mod.count_new_copies([tmp_path], time.time() - 1800) == {"care_read": 1}


def test_decide_alerts_once_after_three_diff_runs_and_rearms():
    state = {}
    reasons = []
    for _ in range(5):
        state, reason = watch_mod.decide(state, diffs=2, new_alerting=0, consecutive=3)
        reasons.append(reason)
    assert reasons[:2] == [None, None]
    assert reasons[2] and "3 consecutive" in reasons[2]
    assert reasons[3:] == [None, None]
    state, reason = watch_mod.decide(state, diffs=0, new_alerting=0, consecutive=3)
    assert reason is None and state["diff_streak"] == 0 and not state["alerted"]


def test_decide_alerts_once_on_new_copies():
    state, reason = watch_mod.decide({}, diffs=0, new_alerting=4, consecutive=3)
    assert reason and "4 new" in reason
    state, reason = watch_mod.decide(state, diffs=0, new_alerting=1, consecutive=3)
    assert reason is None
    state, reason = watch_mod.decide(state, diffs=0, new_alerting=0, consecutive=3)
    state, reason = watch_mod.decide(state, diffs=0, new_alerting=1, consecutive=3)
    assert reason
