# runtime ops: session copy prune and tg-hub shadow watch

## prune dead runtime session copies

`scripts/prune_runtime_sessions.py` removes `runtime/<profile>/*__pid<N>.session`
(+ `-journal`/`-wal`/`-shm`/`.lock`) only when the pid is gone, the file is older
than `--min-age` (600s) and no process holds it open (`lsof`). source sessions
and non-pid files are never touched. it prints one json summary (counts, bytes);
no file names. `--dry-run` reports without deleting.

- linux: covered by the host disk-hygiene timer or the same script from a user timer.
- macos: `ops/launchd/tg-mcp-runtime-prune.plist.template` (daily 04:17), fill
  `__REPO__`/`__HOME__`, install as a user launch agent.

## tg-hub shadow watch (every 30 min)

`scripts/hub_shadow_watch.py` runs `scripts/hub_read_shadow.py` (receiver read
rpc vs direct read mcp, content-free diff), counts new `__pid*.session` copies
per profile since the previous run and alerts the owner once per episode when
diffs > 0 for 3 consecutive runs or new copies appear in a non-excluded profile
(`--exclude-profile` globs for profiles that use copy mode by design, e.g.
actions). an episode re-arms after a clean run; a failed alert retries next run.

units: `ops/systemd/tg-hub-shadow.{service,timer}` (user units). local config,
never committed:

- `~/.config/tg-hub-shadow/env`: `TG_REPO`, `HUB_SOCKET`, `READ_CONFIG`,
  `READ_SERVER`, optional `EXTRA_ARGS` (e.g. `--exclude-profile '*actions*'`);
- `~/.config/tg-hub-shadow/peers.json`: json list of up to 20 numeric peer ids.

state: `~/.local/state/tg-hub-shadow/{shadow.jsonl,watch.jsonl,watch.json}` (0600).
