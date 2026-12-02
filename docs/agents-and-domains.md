# one operational layer for agents, context and domains

product direction, 2026-12-02. the universal aiki entry serves both our existing
agents and independent recipient installations. the friend-facing kit is a
configuration of that architecture, not a second system developed alongside it.

## attach an agent, not another set of connections

a specialist agent consists of a reusable role, an execution host, permitted
context references and a capability profile. it uses the same aiki entry as the
owner's general agent, with its own principal and current grants. adding a
specialist should not require pairing the same accounts or importing private
history again.

an agent card should expose:

- its role and actual execution route, including whether it can run unattended;
- which sources it can retrieve and what source coverage/time means;
- enabled operations, limits and the original authority for a task;
- the canonical task and any delegated stage, current state and pending effects;
- the next useful observation, owner decision if needed, and return channel;
- pause, cancellation and credential revocation through existing controls.

these are proposed management fields, not a claim that a new agent-management
api or interface has shipped. generic role templates travel with the product;
deployment identities, credentials, personal instructions and private context
bindings stay in the individual installation.

```text
owner / recipient
    → general agent or ready specialist
    → same aiki entry, distinct consumer identity
    → permitted tools + retrieved domain context
    → one canonical task and verified result
```

the operator's view should be able to answer who owns a task, what the agent can
access, what changed and what the person must do next. do not require the person
to supervise every worker or maintain independent task lists for each model.
when an external host owns the task, preserve its mapping; when aiki owns it,
retain one coordinator across specialist stages.

## domains are sources behind the entry

| domain | useful composition | scope remains with |
| --- | --- | --- |
| telegram/whatsapp | conversation context and permitted actions for several agents | provider accounts, target policy and action receipts |
| tasks and orchestration | delegate a bounded outcome and recover it after disconnect | canonical task/coordinator and stage identity |
| personal health | retrieve authorized orientation, summaries and supported source observations | the installation owner's private health provider |
| authorized care cases | retrieve permitted case context, source evidence and coordination state | originating care project and each case's access boundary |
| calendar/projects/recordings | select additional context and actions for a specialist | corresponding domain provider and source permissions |
| home wi-fi/network | inspect connectivity, clients and network health; perform separately permitted management actions | installation-local controller, network scope and operation-specific permissions |

personal health and care-case access are different grants. access to one case
does not imply access to every case, and the maintainer's access does not travel
with the plugin or a role template. recipient installations use their own sources
and authorizations. a ready agent's consumer identity must be bound to the exact
approved sources; a general read/write grant cannot replace case-level checks.

retain source-owned context rather than copying all records into a universal
memory. the agent retrieves the minimum relevant projection with provenance,
coverage and timestamps. a successful status call establishes a working read
route; it does not prove that every source observation or sensor is current.
raw files and clinical case content remain outside distributable product files.

home wi-fi is another domain of this same entry. network observations and
configuration changes are distinct capabilities; a read route does not establish
an accepted management route. an assigned network agent can diagnose a connection
or prepare a change using permitted controller operations. actual configuration
changes preserve the exact target, authority, connectivity impact and recovery
route. controller credentials and household identifiers remain private.

## adopt the same layer ourselves

there are already working entry routes and domain integrations. source work
must converge those routes into the existing common entry instead of making
friends adopt an architecture our own consumers bypass permanently.

inventory each actual consumer, including unattended launchers, with:

- host/client, current launcher and authenticated identity;
- module and exact operation, authority/scope and source of private context;
- task/input/operation mapping and any event or result-delivery route;
- accepted revision and evidence, unresolved effects and rollback route.

the installation-specific inventory belongs privately with the existing rollout
records. it must not become another public consumer/account directory.

## migration sequence

1. retain working provider identities and credentials. establish equivalent
   routes and the same effective access behind the existing common entry.
2. move one read operation for an owner interactive consumer; compare source
   identity, result/coverage and account binding with the existing route.
3. migrate cloud clients and actual background launchers in bounded groups.
   accept restart/cold start, source events, exact task resumption and result
   delivery. an installed plugin or running worker alone does not close rollout.
4. add specialist role/context bindings through the same entry. do not fork
   connectors, create another coordinator or widen a specialist's grant.
5. accept action parity only through the provider's existing guards and release
   gates. reconcile an unknown effect before another route may repeat it.
6. retire each old consumer route only after its replacement is accepted; keep
   a tested rollback that preserves task state, ids and event cursors.

coordinating already-running agents does not mean immediately rewriting their
configuration in bulk. a migration receipt names the actual consumer and observed
result. old routes can remain rollback paths while each consumer is accepted.

## acceptance for this architecture

the profile is represented in the local planning catalog:

```sh
python3 tools/catalog.py setup health-context --add personal-health
python3 tools/catalog.py setup health-context --add care-cases
```

these plans use the same plugin as messaging. they do not activate a health
source, grant access or install a specialist.

two agent identities use one entry with different capability/context access.
each can complete its permitted task; cross-agent/cross-case requests are denied
at the provider. a role change does not acquire another agent's context. a
delegated stage returns into the original task. revocation affects subsequent
calls, and unknown prior effects remain available for reconciliation.

all current owner consumers eventually use this layer or have an explicit
documented adapter/exception. the same release can then be delivered to a friend
without carrying the owner's accounts, records or consumer list.

[universal plugin](universal-plugin.md), [setups](setups.md),
[source and delivery ownership](development-model.md).
