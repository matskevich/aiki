#!/usr/bin/env python3
"""Prune per-pid telethon runtime session copies left by dead processes.

Portable (macOS launchd / linux systemd) companion of the in-process prune from
#35. Only files named ``*__pid<N>.session`` (+ ``-journal``/``-wal``/``-shm``/
``.lock``) under ``data/sessions/runtime/<profile>/`` are candidates. A copy is
kept when its pid is alive, it is younger than ``--min-age`` or any process
holds it open (``lsof``). Source sessions and non-pid files are never touched.
Prints one JSON summary line; file names and contents are not printed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

RUNTIME_COPY = re.compile(r"__pid(\d+)\.session(?:-journal|-wal|-shm|\.lock)?$")
DEFAULT_ROOT = Path(__file__).resolve().parents[1] / "data/sessions/runtime"


def pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def open_files_under(root: Path) -> set[str] | None:
    """Paths under root held open by any process; None when lsof is unavailable."""
    lsof = shutil.which("lsof") or ("/usr/sbin/lsof" if Path("/usr/sbin/lsof").exists() else None)
    if not lsof:
        return None
    try:
        result = subprocess.run([lsof, "-nP", "-Fn"], capture_output=True, text=True,
                                timeout=120, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return None
    prefix = str(root.resolve()) + os.sep
    held = set()
    for line in result.stdout.splitlines():
        if line.startswith("n") and line[1:].startswith(prefix):
            held.add(line[1:])
    return held


def prune(root: Path, *, min_age: float = 600, apply: bool = True, now: float | None = None,
          alive=pid_alive, held: set[str] | None = None) -> dict:
    now = time.time() if now is None else now
    removed = kept_alive = kept_fresh = kept_open = 0
    freed = 0
    if not root.is_dir():
        return {"root_present": False, "removed": 0, "bytes": 0}
    root_real = str(root.resolve())
    for profile in root.iterdir():
        if not profile.is_dir() or profile.is_symlink():
            continue
        with os.scandir(profile) as entries:
            for entry in entries:
                match = RUNTIME_COPY.search(entry.name)
                if not match or not entry.is_file(follow_symlinks=False):
                    continue
                try:
                    info = entry.stat(follow_symlinks=False)
                except FileNotFoundError:
                    continue
                path = os.path.join(root_real, profile.name, entry.name)
                if held is not None and path in held:
                    kept_open += 1
                    continue
                if now - info.st_mtime < min_age:
                    kept_fresh += 1
                    continue
                if alive(int(match.group(1))):
                    kept_alive += 1
                    continue
                if apply:
                    try:
                        os.unlink(entry.path)
                    except FileNotFoundError:
                        continue
                removed += 1
                freed += getattr(info, "st_blocks", 0) * 512 or info.st_size
    return {"root_present": True, "removed": removed, "bytes": freed,
            "kept_alive_pid": kept_alive, "kept_fresh": kept_fresh, "kept_open": kept_open}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--min-age", type=float, default=600)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--no-lsof", action="store_true", help="skip the open-file check")
    args = parser.parse_args(argv)
    held = None if args.no_lsof else open_files_under(args.root)
    if held is None and not args.no_lsof:
        print(json.dumps({"error": "lsof_unavailable"}), file=sys.stderr)
        return 2
    report = prune(args.root, min_age=args.min_age, apply=not args.dry_run, held=held)
    report.update(dry_run=args.dry_run, observed_at=int(time.time()))
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
