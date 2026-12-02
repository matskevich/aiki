# reusable peer components for the universal plugin

source review: 2026-12-02. no external code was installed or executed, accounts
paired or services migrated. descriptions and reviewed test bodies are source
evidence, not acceptance of a live deployment. private correspondence stays
outside this distributable material.

the most relevant public toolkit is [deedkit](https://github.com/GoSync-Inc/deedkit),
reviewed at `c792b5f1ee088349d93c7dff545606a8150733ab` (commit dated
2026-12-01). it has expanded from a messaging archive to independently configured
modules behind an mcp/http gateway. original code is mit-licensed; dependencies
retain their own terms. inspect the selected release and dependencies before
packaging. [snapshot](https://github.com/GoSync-Inc/deedkit/tree/c792b5f1ee088349d93c7dff545606a8150733ab).

## what is useful for aiki

| candidate | existing aiki capability | useful delta and decision |
| --- | --- | --- |
| calendar backend | existing connected calendar providers; no previously cataloged portable calendar module | first functional reuse candidate: google and icloud/caldav, shared availability, busy-only access and planned event changes |
| archive and processing | live conversation access and document/ocr jobs | optional indexed deep-history search with russian morphology, passages and processing readiness; keep existing extraction |
| gateway diagnostics | dynamic catalog, grants, revocation and operation ledger | adapt module availability/build mismatch and isolation contracts, preserving our gateway |
| durable subscriptions | task watches and source adapters | an additional archive event source; preserve subscription owner, cursor and explicit acknowledgement |
| recordings | existing media/plaud routes | optional omi/plaud provider for recipients; compare the exact missing operation before adding an archive |
| voice calls | communication profile and audio input | future module candidate, explicitly experimental; keep outside the first messaging bundle |

calendar distinguishes account, person and calendar, supports busy-only visibility
and refuses to treat missing/stale sources as known free time. first reuse it
through its scoped api for availability search. planned event writes need later
action acceptance. [calendar service](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/services/calendar/docs/SERVICE.md).

archive search adds a different outcome from on-demand extraction: finding
already processed historical material without first locating the original
message. its storage/processing burden makes it optional. retain coverage and
freshness, choose permitted chats and do not require a full private history
import for the basic plugin. [messaging/file overview](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/README.md).

## the architecture stays one plugin

```text
recipient's agent → aiki stable entry → selected provider
                                      ├ existing messaging/runtime
                                      └ deedkit module on recipient infrastructure
```

deedkit's gateway can sit behind our provider adapter instead of becoming a
second visible connection. use one scoped credential for this consumer; let
deedkit retain its backend credentials, sessions and policies. never forward the
recipient's aiki credential to unrelated providers or start another messenger
client against an existing session.

deedkit already has compact discovery/call routing alongside native module tools.
our stable interface overlaps an existing mechanism. choose one front door and
an explicit mapping; avoid recursive discovery or competing catalogs.
[compact routing](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/services/gateway/src/agent_gateway/dispatch.py),
[tool search](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/services/gateway/src/agent_gateway/catalog_search.py).

## gateway improvements worth adapting

- expose actual module build/manifest separately from permissions and account
  state; a catalog operation may be absent from an installed backend build;
- preserve healthy modules when another is unavailable;
- isolate long calls and bulk transfers from ordinary metadata reads;
- give bounded parameter errors and the next useful action without echoing
  private values or making the person debug schemas.

the reviewed diagnostics source implements build-aware unavailable states. a
reviewed test asserts that saturated calls and bulk-file pools do not prevent
calendar/messaging metadata calls. that test was not executed in this review;
its body does not prove aiki already has those runtime budgets.
[diagnostics](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/services/gateway/src/agent_gateway/diagnostics.py),
[isolation test](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/services/gateway/tests/test_backend_isolation.py).

subscription fetch, acknowledgement, hint delivery and an actual host turn stay
separate. the documented source can emit committed references and signed hints;
it does not prove an arbitrary idle ready agent will resume. connect it to the
existing task continuation, with one coordinator and a verified return route.
[subscriptions](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/SUBSCRIPTIONS.md).

## related projects

| project | decision |
| --- | --- |
| [claude-server-setup](https://github.com/egerev/claude-server-setup) | reuse the agent-led onboarding idea. its paired telegram bot controls an agent; it does not expose a user's personal telegram archive. keep aiki's scoped credentials and action controls rather than copying permission/bootstrap policy |
| [agent-estimate](https://github.com/egerev/agent-estimate) | optional builder/operator tool for backlog effort and observed usage. its forecast accuracy is explicitly unproven and dollars are api-equivalent, not subscription spend |
| [superflow](https://github.com/egerev/superflow) | evaluate as a development workflow, including bounded autonomy and review depth matched to change. no hooks or permission defaults installed in this review |
| [sparemesh](https://github.com/egerev/sparemesh) | shared-compute design and pilot planning, not an implemented drop-in scheduler; outside the first plugin scope |

## next bounded integration

1. keep existing messaging provider identities and the universal aiki entry.
2. bring module availability/build diagnostics into the plugin contract.
3. prepare deedkit calendar as an optional provider behind that entry; the
   [synthetic binding](../examples/deedkit-provider.json) contains no credential,
   live endpoint or installation claim.
4. in an isolated recipient-owned setup, accept two controlled calendars:
   compare busy/free output, deny out-of-scope detail and preserve unknown for a
   missing source. verify adding the module through an already connected client.
5. after read acceptance, assess one planned event write with replay/conflict
   handling. archive-backed search is the next independent module experiment.

the personal-install recipe reports synthetic startup checks, not a fully
accepted account-pairing/tls/calendar journey, and warns that tags lag expanded
source. pin a compatible artifact during integration rather than promising
unversioned main. [personal install](https://github.com/GoSync-Inc/deedkit/blob/c792b5f1ee088349d93c7dff545606a8150733ab/docs/personal-install.md).

this review prepares reuse; it does not propose a wholesale migration or fork.
useful recipient operation still needs its own acceptance.

calendar is now a source-reviewed candidate in the catalog and connected-work
profile. `python3 tools/catalog.py setup connected-work --add calendar` inspects
that plan; it does not install or activate the provider.
