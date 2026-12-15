#!/usr/bin/env python3
"""Periodic tg-hub shadow watch (timer entrypoint). Content-free.

Each run:
1. runs ``scripts/hub_read_shadow.py`` (hub rpc vs direct read MCP, diff without
   message text) for the peers listed in a LOCAL peers file;
2. counts new ``*__pid<N>.session`` runtime copies (mtime after the previous
   run) per profile under the given runtime dirs;
3. alerts the owner ONCE per episode when diffs > 0 for ``--consecutive`` runs
   in a row, or when new copies appear in non-excluded profiles. The episode
   re-arms after a clean run.

Peers, socket and runtime paths are local configuration; nothing personal is
stored in this repository. State: ``<state-dir>/watch.json`` and
``<state-dir>/watch.jsonl`` (0600).
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from prune_runtime_sessions import RUNTIME_COPY  # noqa: E402


def count_new_copies(dirs: list[Path], since: float) -> dict[str, int]:
    counts: dict[str, int] = {}
    for root in dirs:
        if not root.is_dir():
            continue
        for profile in root.iterdir():
            if not profile.is_dir() or profile.is_symlink():
                continue
            with os.scandir(profile) as entries:
                for entry in entries:
                    if not entry.name.endswith(".session"):
                        continue
                    if not RUNTIME_COPY.search(entry.name):
                        continue
                    try:
                        if entry.stat(follow_symlinks=False).st_mtime > since:
                            counts[profile.name] = counts.get(profile.name, 0) + 1
                    except FileNotFoundError:
                        continue
    return counts


def run_shadow(args, peers: list[int]) -> dict:
    command = [sys.executable, str(ROOT / "scripts/hub_read_shadow.py"),
               "--socket", args.socket, "--config", args.config, "--server", args.server,
               "--limit", str(args.limit), "--log", str(args.state_dir / "shadow.jsonl")]
    for peer in peers:
        command += ["--peer", str(peer)]
    try:
        result = subprocess.run(command, capture_output=True, text=True,
                                timeout=args.timeout, check=False)
    except subprocess.TimeoutExpired:
        return {"error": "shadow_timeout"}
    for line in reversed(result.stdout.strip().splitlines()):
        try:
            summary = json.loads(line)
        except ValueError:
            continue
        if isinstance(summary, dict) and "peers" in summary:
            return summary
    return {"error": "shadow_failed", "returncode": result.returncode}


def decide(state: dict, diffs: int, new_alerting: int, consecutive: int) -> tuple[dict, str | None]:
    """Pure episode logic: returns new state and an alert reason (or None)."""
    streak = state.get("diff_streak", 0) + 1 if diffs > 0 else 0
    reason = None
    alerted = dict(state.get("alerted", {}))
    if diffs > 0 and streak >= consecutive and not alerted.get("diff"):
        reason = f"tg-hub shadow: diffs in {streak} consecutive runs"
        alerted["diff"] = True
    if diffs == 0:
        alerted.pop("diff", None)
    if new_alerting > 0 and not alerted.get("copies"):
        reason = (reason + "; " if reason else "tg-hub shadow: ") + \
            f"{new_alerting} new __pid*.session copies since last run"
        alerted["copies"] = True
    if new_alerting == 0:
        alerted.pop("copies", None)
    return {**state, "diff_streak": streak, "alerted": alerted}, reason


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--socket", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--server", default="tgmcp_read")
    parser.add_argument("--peers-file", type=Path, required=True,
                        help="local JSON list of numeric peer ids (max 20)")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--runtime-dir", type=Path, action="append", default=[])
    parser.add_argument("--exclude-profile", action="append", default=[],
                        help="glob of runtime profiles that use copy mode by design")
    parser.add_argument("--consecutive", type=int, default=3)
    parser.add_argument("--alert-cmd", default=str(Path.home() / ".local/bin/owner-alert"))
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--no-alert", action="store_true")
    args = parser.parse_args(argv)
    os.umask(0o077)
    args.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    peers = [int(p) for p in json.loads(args.peers_file.read_text())][:20]

    state_path = args.state_dir / "watch.json"
    try:
        state = json.loads(state_path.read_text())
    except (OSError, ValueError):
        state = {}
    now = time.time()
    since = float(state.get("last_run_ts") or now - 1800)

    summary = run_shadow(args, peers)
    if "error" in summary:
        diffs = len(peers) or 1
    else:
        diffs = int(summary["peers"]) - int(summary["matched"])
    copies = count_new_copies(args.runtime_dir, since)
    alerting = {k: v for k, v in copies.items()
                if not any(fnmatch.fnmatch(k, g) for g in args.exclude_profile)}
    new_alerting = sum(alerting.values())

    previous_alerted = dict(state.get("alerted", {}))
    state, reason = decide(state, diffs, new_alerting, args.consecutive)
    state["last_run_ts"] = now
    alert_sent = None
    if reason and not args.no_alert and Path(args.alert_cmd).exists():
        detail = f"{reason}. profiles: {', '.join(sorted(alerting)) or '-'}"
        result = subprocess.run([args.alert_cmd, "--kind", "tg_hub_shadow", "--message",
                                 detail[:700], "--request-id",
                                 f"tg-hub-shadow-{int(now)}"],
                                capture_output=True, text=True, timeout=60, check=False)
        alert_sent = result.returncode == 0
    if reason and not alert_sent and not args.no_alert:
        # retry on the next run instead of silently consuming the episode
        state["alerted"] = {k: v for k, v in state["alerted"].items()
                            if previous_alerted.get(k)}
    entry = {"observed_at": int(now), "shadow": summary, "diffs": diffs,
             "new_copies": copies, "new_copies_alerting": new_alerting,
             "diff_streak": state["diff_streak"], "alert_reason": reason,
             "alert_sent": alert_sent}
    with (args.state_dir / "watch.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, sort_keys=True) + "\n")
    tmp = state_path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, sort_keys=True))
    os.replace(tmp, state_path)
    print(json.dumps(entry, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
