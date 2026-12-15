# telegram component

`components/telegram` is the public telegram provider of aiki: a dual-plane mcp
with separate read and guarded action servers, rate limits, anti-spam controls,
session isolation and the original preview → approval code → confirm → readback
write path. it is a sanitized export of a private development source: one exact
source revision, an explicit file allowlist, generic configuration templates and
no source history. `components/telegram/EXPORT.json` lists the exported files and
their sha-256 digests; the installer refuses a tree that does not match it.

the component contains no sessions, credentials, account identifiers, team routes
or owner deployment files. every recipient uses their own telegram account,
their own `api_id`/`api_hash` from [my.telegram.org](https://my.telegram.org)
and isolated local state.

## install

requires python 3.11+ with venv/pip on macos or linux. from an aiki checkout:

```sh
git clone https://github.com/matskevich/aiki.git && cd aiki
python3 tools/telegram_install.py install
```

the installer copies the component into
`~/.local/share/aiki/providers/telegram/releases/<digest>`, creates its own
virtualenv, keeps `state/` (sessions, quotas, approvals, idempotency) and
`telegram.env` outside the release, and writes:

| file | purpose |
| --- | --- |
| `bin/telegram-read` | stdio launcher for the read server |
| `bin/telegram-actions` | stdio launcher for the guarded action server |
| `bin/telegram-login` | qr login that creates your own read session in `state/sessions` |
| `read.json`, `actions.json` | aiki provider bindings for those launchers |

pass `--home PATH` before the command for a different aiki home. re-running
`install` after an update adds a new release directory and switches `current`;
state and `telegram.env` are retained.

## connect

1. put your `TG_API_ID`, `TG_API_HASH` and `TG_EXPECTED_USERNAME` into
   `~/.local/share/aiki/providers/telegram/telegram.env`. the values stay in that
   private file; do not paste them into an agent conversation.
2. run `~/.local/share/aiki/providers/telegram/bin/telegram-login` and scan the qr
   code in your telegram app.
3. connect the read server behind the single aiki entry and probe it:

```sh
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki connect telegram \
  --provider ~/.local/share/aiki/providers/telegram/read.json
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki doctor telegram --timeout 15
```

`doctor` proves only that the catalog starts (`tools/list`). call `tg_auth_status`
and one bounded read to verify your account. actions are a separate server with
an empty allowlist by default; enable them only for a concrete task, following
[agent start](../components/telegram/docs/AGENT_START.md) and the
[activation contract](telegram-activation.md).

the component can also run standalone with any mcp client: see its
[handoff](../components/telegram/docs/HANDOFF.md).

## source and updates

changes are developed in the private source and arrive here only through the
export gate (secret scanner, private-literal and pattern checks, link check) and
the normal aiki release review. issues and pull requests against
`components/telegram` are welcome; accepted changes are ported to the source.
