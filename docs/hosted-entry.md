# one installation hosted temporarily

an operator may host one recipient's aiki while their agent stays on their own
computer. use a separate os user, state directory, credential and service. the
host operator can administer this machine; obtain the recipient's consent before
pairing their accounts. never reuse the maintainer's account or session.

`aiki-host` adds authenticated streamable http to the existing six-tool entry.
install the narrow wheel with the `hosted` extra. initialize a private home with
`aiki-plugin --home /private/aiki init`, then inject `AIKI_HOST_BEARER` through the
installation's credential runtime and run:

```sh
aiki-host --home /private/aiki --public-url https://your-host.example/recipient/mcp --port 18966
```

it listens on loopback by default. `--bind` may select a private interface for an
existing reverse proxy. expose only the authenticated `/mcp` route through https.
no query-string credentials, account credentials in chat, or unprotected port.
this slice uses a dedicated bearer and does not implement oauth or a login wizard.
clients requiring oauth need a separately accepted adapter.

accept authenticated initialize and discovery, rejection of missing/wrong keys,
a useful operation against the recipient's own source, restart and credential
revocation. an empty catalog means no accounts connected, not successful telegram
onboarding. hosting tools alone does not install an incoming-event receiver or a
persistent agent worker. accept each of those separately.

keep provider versions, launcher references, data ownership and a migration
manifest outside version directories. check free disk before pairing and before
starting any replica. on migration reconcile in-flight operations, stop the old
event consumer, prepare the new host, reauthorize where the provider requires it,
and accept the same scenario before changing the client's endpoint. stop the new
service and restore the old endpoint only after reconciling unknown effects.

source transport is covered by synthetic authentication/origin/catalog checks.
an operator deployment or this document does not establish a recipient's account,
client compatibility, background continuation or independent installation.
