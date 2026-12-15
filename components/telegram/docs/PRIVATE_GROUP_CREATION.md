# private group creation, rename, delete

## owner decision (2026-12-15)

verbatim owner approval (speech-to-text), 2026-12-15:

> «да, одним сообщением. группа с любым названием в телеграме, ботфаза [botfather], …»

meaning for this repository:

- `tg_create_private_group` no longer requires the NEW group's title to be in
  `TG_ACTIONS_ALLOWED_GROUPS` (before: required even for `dry_run`). any title
  (1..128 chars) is allowed.
- unchanged gates: `dry_run` -> one-time `approval_code` (min age) ->
  `confirm=true` + exact `confirmation_text`, idempotency window, write guard.
- new gates: a rolling 24h creation limit (`TG_ACTIONS_CREATE_GROUP_DAILY_LIMIT`,
  default 5; every confirmed attempt counts, also failed/unknown ones) and local
  receipts (attempt + result) in `TG_ACTIONS_CREATED_GROUPS_FILE`
  (default `data/anti_spam/action_created_groups.json`, gitignored).
- the created group's ids (`<id>` and `-<id>` for basic groups, `<id>` and
  `-100<id>` for supergroups) are auto-added to a LOCAL dynamic allowlist, so
  follow-up guarded actions (`tg_rename_group`, `tg_add_member_to_group`,
  `tg_send_message`, ...) work without editing env. the env allowlist itself and
  any real ids stay in local config, never in this repository.
- `@BotFather` as an allowed target for `tg_run_bot_steps` (`/newbot`,
  `/setdomain`, `/mybots`, ...) is a local env allowlist entry
  (`botfather` and its numeric id); the normal confirmation flow applies.

## tools

| tool | target rule | notes |
| --- | --- | --- |
| `tg_create_private_group(title, users=[], kind=basic\|supergroup\|forum)` | any title | `kind=supergroup` with no users = a group with only the owner; basic groups need >=1 invitee (telegram rule). result has `allowlisted_targets`, `daily_remaining` |
| `tg_rename_group(group, expected_title, title)` | env or created-groups allowlist | refuses if the current title differs from `expected_title`; returns `readback_title` |
| `tg_delete_created_group(group, expected_title)` | ONLY groups recorded by `tg_create_private_group` and created by the actor | irreversible; removes the ids from the dynamic allowlist; independent readback required |

`tg_get_actions_policy` reports `created_group_targets` and the creation budget.

## botfather web-login credentials (investigated, not implemented)

question: can the web-login client id/secret that botfather shows in its mini
app be read robustly via `messages.requestWebView` + a headless browser?

answer: no, not robustly; no tool was added.

- `RequestWebViewRequest` / `RequestMainWebViewRequest` are write-classified
  requests (they start a signed mini-app session); the returned url carries
  `tgWebAppData` = owner-signed init data that grants full bot management in
  that page (token revoke, transfer, delete). handing it to a browser process
  widens the secret surface beyond the guarded actor.
- the botfather mini app is an undocumented, frequently changing spa that
  expects the telegram webview bridge (`window.TelegramWebviewProxy`
  postEvent); a headless browser without it renders partially and selectors
  break without notice. any scraper would be best-effort, not a guarded,
  verifiable read with stable readback.
- the result itself is a secret: a read tool would have to return it into an
  agent transcript, which this repository forbids for session/auth material.

supported path instead: chat-based botfather steps through `tg_run_bot_steps`
(`/mybots` -> bot -> settings buttons) with the normal confirmation flow; if a
credential must be obtained, the owner opens the mini app on a trusted device
and stores the value in the secret store directly.
