# diagnose and recover an installation

use this guide from the actual client that failed. preserve the working
installation, personal profile, pending task and operation identities. diagnose
the failing layer before changing code or repeating an external action.

## first useful checks

for the narrow installed kit, use its stable launcher, adjusting the home only
if this installation chose another location:

```sh
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki status
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki doctor telegram --timeout 15
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki skills
```

`status` reads local configuration. `doctor` checks enabled provider catalogs;
it does not establish account authorization, a useful read, events or recovery.
`skills` lists the active release's instructions. the current agent must load
them; a copied client-specific skill folder needs its own refresh after updates.
run these commands on the installation's host, not on an unrelated laptop.

| symptom | recipient agent's next useful action | maintainer boundary |
| --- | --- | --- |
| plugin missing from one client | inspect that client's supported connection, tool selection and current instructions; reconnect it once after preserving in-flight operations | a working local codex does not accept chatgpt or a phone client |
| catalog available, account read fails | check the provider's own account/auth status; use its personal login flow when needed | never send qr, codes, passwords or sessions to a support group |
| permitted send asks for permission again | recover the mandate and exact target; compare client controls and provider policy; apply the supported scoped configuration | do not disable confirmations, expand targets or override a policy denial |
| send timed out | inspect the original operation and independently read the destination | unknown effects cannot be repaired by resending with a new id |
| new replies do not resume work | inspect the existing task, subscription, cursor and receiver; recover replies in the gap | installing an mcp server does not install a coordinator or event worker |
| remote hosted endpoint is unavailable | collect a sanitized failure receipt from the affected client and send it through the agreed setup conversation | the host operator repairs its service; recipient login access is not server administration |
| regression after a local package update | preserve state, use the installed `plugin_install.py rollback`, reconnect the client and repeat the original useful read | a hosted rollback belongs to its operator; a new incompatible state schema needs a migration |

do not print provider bindings, resolved environment, authorization headers,
session files or raw private correspondence while diagnosing. a useful support
receipt contains the installation alias, client/surface, package version,
observation time, failing tool and phase, sanitized error class and existing
task/operation reference. mark uncertain external effects explicitly. keep raw
logs private; share only the relevant redacted excerpt when needed.

## accepting recovery

repeat the original useful operation from the same intended client, with the
same account and scope. restart the relevant process and repeat a permitted
read. for messaging follow-through, close the client, receive an ordinary late
reply and deliver the result in the original task once. a restart or healthy
catalog alone does not close the incident.

the host operator owns process supervision, bounded restart, dependency and
credential failures, per-installation isolation and the hosted rollback. the
recipient agent owns its supported client configuration and local installation
within the recipient's mandate. a restricted pairing key is not a repair shell.
do not ask the recipient to build a missing shared gateway as a workaround.

## chatgpt is a separate acceptance route

an authenticated https endpoint that accepts a static bearer token is useful
for compatible agent clients. it is not by itself a complete chatgpt connection.
the current host adapter is a bearer boundary, not an oauth authorization server.
choose an accepted oauth adapter or an authorized secure mcp tunnel, then check
the recipient's actual workspace permissions and supported surface. keep the
account boundary and grants; never switch a private endpoint to no authentication.

first accept a known own-account read from chatgpt web, a fresh conversation,
host restart and reconnection. accept phone use separately when that surface
supports the selected connection. `ready in all clients` is not a useful claim
without named clients and their evidence. use the current official
[custom mcp guide](https://developers.openai.com/api/docs/guides/custom-mcp-server)
and [tunnel guide](https://developers.openai.com/api/docs/guides/secure-mcp-tunnels)
for supported transport and permissions.
