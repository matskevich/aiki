# universal plugin: architecture review

reviewed 2026-12-02 against the portable entry, installer, provider routing and
current installation evidence. this is a source review and implementation order,
not an independent security audit or a claim that recipient rollout is complete.

## keep the core

retain one stable entry, independently enabled providers, provider-owned accounts
and action controls, and a durable task with event/operation identities. keep
personal configuration and state outside version directories. the same release
should serve a laptop, private server or home computer through client adapters.
no separate implementation per friend and no second task coordinator per outcome.

the current narrow package accepts owner reads/composition and update/rollback.
the first independent recipient, remote app route and full asynchronous result
still need their own acceptance. prioritize that missing path before new domains.

## next implementation gates

the [behavior and permission contract](behavior-and-permissions.md) covers a
cross-layer release gap: read-only tool access alone does not carry the
maintainer's delegated execution behavior. skills are now bundled and tool
selection is visible; provider authority and actual recipient behavior still
need their own acceptance.

| order | observed gap | source change | acceptance |
| --- | --- | --- | --- |
| 1 | local configuration and a successful tools/list do not establish an installed experience | installer state machine for account, read, ordinary events, same-task wake, result and recovery; consume the provider's actual health/auth contract | first recipient completes the flow with their own account, including a late ordinary reply after client close and restart |
| 2 | a local codex connection does not appear automatically in hosted apps | reusable host service and client adapters; select the supported private-tunnel or authenticated https route | the intended gpt/claude client reads telegram and whatsapp; local acceptance does not stand in for phone/cloud acceptance |
| 3 | missing owner actions can remain in chat outside the notification chain | canonical input creation and push receipt in the same supported request path | login/access input has one bound actionable notification; answer resumes the same input; stale/replaced questions cannot act |
| 4 | an archived auth status or a healthy process can conceal a failed event source | fresh provider-specific health, one outage transition and an executable recovery path | terminal auth failure parks for login, preserves cursor and produces one request; real recovery resumes the old task without duplicates |
| 5 | update commands exist, while the maintained binary channel and host job are not accepted | versioned artifact channel, compatible dependency set, host-managed update check and rollback | existing configuration, grants, pending tasks/cursors and actual consumers survive update and rollback on recipient hosts |

source ownership stays with the component: provider auth/events in that provider,
canonical questions and delivery in the coordinator/attention runtime, packaging
and truthful composition status in aiki. private evidence remains in its case.
these gates are not five competing repairs of the same installed runtime.

## diagnostics before another onboarding

`aiki doctor [modules...]` checks the current catalogs independently and reports
bounded probe latency. an unavailable optional provider does not erase the result
of a healthy one. disabled and unpublished modules are not launched. output names
the unverified account, useful-read, incoming-event, continuation and recovery
layers; catalog access cannot turn those layers green.

this diagnostic is implemented in the source package. it is not the complete
activation wizard or a hosted authentication service. exact account/event probes
must come from the provider's documented contract, not guesses about tool names
or an operator-filled success file. see [telegram activation](telegram-activation.md).

## speed: measure the expensive boundary

`MCPProvider` opens a connection, initializes and checks current tool schemas for
each dispatch. stdio providers can start a process on every call. `ProviderDirectory`
reloads local routes; discovery/description read the local catalog. measure these
separately before choosing a cache or connection pool.

record cold/warm startup, transport/auth/catalog, provider operation, event arrival,
coordinator wake and result delivery. use median and tail latency only with enough
samples. separate real provider traffic from a synthetic local benchmark; recovering
a previous receipt is not a new successful read. include model invocations and
cost per completed outcome, without running a model on unchanged polls.

if startup dominates, first reuse a provider-owned long-lived service or consider
a bounded connection pool. preserve current-schema validation, credential rotation,
per-call grants, disablement, cancellation and ownership of the session context.
MCP/AnyIO task-group contexts must open and close in their owning task. retrying
an unknown dispatched write is never a speed optimization. benchmark the same
outcome before and after, including disconnect and partial-provider failures.

a small local source benchmark on 2026-12-02 used three synthetic stdio calls:
median 694 ms (range 591–786 ms). five recoveries of an existing operation receipt
had median 0.10 ms. these are different operations; the latter does not demonstrate
faster fresh reads. no network provider, recipient device, warm pool or tail-latency
improvement was measured. this motivates startup measurement, not an accepted
pooling rollout or a performance promise.

## adoption evidence, not an account directory

keep an installation-local matrix of recipient/host, client, package/provider
versions, own-account match, read, ordinary events, continuation, recovery and
update/rollback. each cell links a minimal private receipt with a timestamp and
source; a role description or sent archive is not a passed cell.

use existing dialogue feedback and the owning case. the maintainer turns an
observed failure into a reproducible source fix and a release, then tests that
same case again. the recipient need not re-enter private conversations into
public issues or become the integration maintainer. share only sanitized gaps
and reusable fixes through the common repository.

keep these states distinct: proposed, source-checked, packaged, delivered,
installed, accepted in the actual client, and useful to the recipient. deployment
frequency alone does not demonstrate adoption or improved experience.

[app hosting](app-hosting.md), [installation and updates](plugin-installation.md),
[one plugin](universal-plugin.md), [development model](development-model.md).
