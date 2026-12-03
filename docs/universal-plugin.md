# one aiki plugin, growing capabilities

product direction, 2026-12-02. one connection is the unit delivered to the
recipient's agent. setups are capability profiles behind that connection.
adding whatsapp, tasks or a future provider should not require installing a new
aiki plugin or replacing the agent the person already uses.

normal telegram setup includes the full [activation contract](telegram-activation.md).
the [behavior and permission contract](behavior-and-permissions.md) also belongs
in the recipient kit: assistant identity, prior authority, scoped actions and
actual continuation must travel with the tools.
catalog reachability or one read is not full installation acceptance. use the
[architecture review](architecture-review.md) for the next implementation gates.

## reuse the existing mechanism

the owning implementation already has a messaging gateway over existing
providers and a capability runtime with six stable operations:

```text
recipient's existing or ready agent
    → one aiki entry and agent instructions
    → discover → describe → read / invoke → operation receipt
    → selected providers: telegram, whatsapp, tasks, other services
```

the actual names are `infra_discover`, `infra_describe`, `infra_read`,
`infra_invoke`, `infra_operation`, with `infra_report` for assigned reporting.
capability schemas, revisions and grants live behind the stable tool list.
provider bindings can be added without reconnecting that consumer. the consumer
still needs initial authentication and permission for the new account/service;
tool discovery does not grant those rights.

this extends the existing sources; it does not introduce another gateway or
copy provider implementations into aiki. documentation, source checks, an owner
deployment and a distributable recipient installation remain separate evidence.

## what comes in the product

- one versioned connection package and short agent entry;
- capability discovery, account state and source-aware working conventions;
- messaging providers enabled through the recipient's own connections;
- optional durable tasks, coordinator, waits and result delivery;
- a personal role/style profile separate from credentials and shared code;
- module/version information and upgrade/removal behavior for that same entry.

home wi-fi/network observations and management are another domain behind this
entry, alongside personal health, care cases and project context. each domain
keeps its existing provider and separates read access from permitted changes.

telegram and whatsapp belong in the supported module family from the start.
the person may connect either or both; absence of one account must not make an
authorized independent module unusable. a known outage is visible as unavailable,
not silently reported as a complete healthy catalog.

## profiles, not separate installations

| profile | useful behavior | additional work behind the same entry |
| --- | --- | --- |
| messaging | find agreements/files, draft, perform permitted actions | telegram/whatsapp connections and per-account action policy |
| follow-through | collect replies, retain a task, return after a pause | selected coordinator, source observations and a verified return channel |
| connected life/work | include calendar, documents, mail and projects | additional providers and bounded scenario recipes |
| devices | operate an authorized browser or phone for a task | host adapter, device lease and any separate payment route |

read-only and action-enabled are permission settings inside a profile.
speech is an optional interface. a new module does not expand old grants or
automatically start background work. disabling a module must preserve task state
and reconcile in-flight effects before conflicting work is rerouted.

## one coordinator per delegated outcome

ready specialists also use this same entry with a role, allowed context sources
and a separate consumer identity. personal health and authorized care cases are
domain modules; they are not bundled private data. the
[agent/domain model](agents-and-domains.md) defines composition and migration of
our existing consumers, including background jobs.

when a ready host already runs a task durably, use that coordinator with aiki
tools. when our coordinator is needed, the host delegates the outcome and
observes the same canonical task/input/receipt. it must not start another task
that independently repeats messages or purchases.

provider credentials, operation ids and account controls remain provider-owned.
the plugin owns capability routing and dispatch receipts; it does not treat a
returned tool response as verified completion. scheduled reads, event intake
and result delivery are part of the task module, not implied by mcp tool access.

## development acceptance

the first portable slice is the existing stable entry plus messaging modules,
role instructions, account onboarding and a useful scenario. select one client
for internal acceptance, retaining a client adapter boundary for further hosts.
the public product promise stays one plugin; client-specific integration work
belongs to us. do not make the user research transports or rebuild modules.

the decisive composition check keeps one client connected: accept a telegram
read, add a second provider behind the entry, discover and invoke it without a
new aiki connection. verify each provider retains its credentials. check that
grants and disablement take effect, failed unrelated providers cannot block healthy modules, and unknown
writes are not resent after restart. add follow-through under that same entry
and accept a late reply with one task and one delivered result.

reuse existing tests of the dynamic capability runtime. source checks do not
accept an arbitrary hosted client. accept live deployments and critical consumers
through the owning release gates, including the messaging capability audit.

## first owner acceptance, then recipient delivery

runtime reliability work and plugin product work share the existing runtime.
the runtime owner handles worker/wake/recovery changes. plugin work handles the
single entry, module wiring, package and actual consumer acceptance; it must not
start a second repair of that same service.

accept one narrow owner slice first: a useful telegram read through the common
entry, a second allowed read module added without another connection, and then
one late-response task that resumes after restart and delivers one result.
independent read/packaging work can proceed while relevant runtime recovery is
being accepted. the asynchronous promise needs that specific installed runtime
acceptance, not merely its source tests.

deliver the same pinned package and agent entry to a consenting recipient using
their own accounts, with one focused scenario. do not wait for every owner agent
or domain to migrate. calendar, health and wi-fi remain optional capabilities;
they do not block the first messaging/follow-through bundle. subsequent owner
consumers and recipient profiles reuse the accepted path.

## installable entry and remaining work

the narrow entry package now has an [installation guide](plugin-installation.md),
agent instructions and a pinned release channel. it packages six modules of the
existing capability runtime, leaving provider services in their owning projects.
the installer creates a separate environment and a stable launcher; configuration,
grants and operation receipts stay outside the version directories. update and
rollback preserve that state.

owner acceptance on 2026-12-02 used a clean isolated dependency installation,
the authenticated telegram account and a saved-message hash checked against the
source. a health-status provider was added to the same connected client and read
without replacing the connection. a disallowed messaging action stayed denied;
the original receipt survived a process restart. clean update from 0.1.0 to
0.1.1 and rollback preserved both module bindings. private source receipts remain
outside the delivery artifact. this does not establish a friend's installation,
full messaging action release, cloud gateway authorization or background delivery.

the [peer component review](peer-components.md) identifies deedkit calendar as
the first additional functional provider candidate, with archive search later.
reuse selected modules behind this same entry; keep the existing messaging
providers and preserve source ownership.

the profile registry and local planning commands make the common entry explicit:

```sh
python3 tools/catalog.py setups
python3 tools/catalog.py setup messaging --add telegram whatsapp
python3 tools/catalog.py setup follow-through --add telegram --coordinator host-native
python3 tools/catalog.py setup follow-through --add telegram --coordinator aiki
```

all plans identify the same plugin and stable tools. these inspect metadata;
they do not install modules or change accounts. coordinator choice belongs to
the receiving agent's preparation, using actual host capabilities.

1. retain the narrow entry and agent guide. module status distinguishes local
   enablement from actual provider/account availability; a useful live operation
   is still required for acceptance.
2. separate optional account availability from whole-entry authentication while
   preserving provider policy. the existing messaging facade currently validates
   its configured providers together; do not silently weaken that contract.
3. register task/coordinator and result routes through the same provider model.
4. use the reviewed recipient kit for the first independent installation with
   the person's own providers. then release through aiki-friends after its
   access and delivery checks; no publication is implied by a local build.

the installer covers the shared entry. provider pairing, a maintained hosted
release channel and unattended execution each need their own acceptance.
[setups](setups.md), [ready-agent research](ready-agents.md).
