# telegram activation is part of installation

product acceptance contract, 2026-12-02. the universal aiki entry owns the
guided setup and its truthful status; the telegram provider owns pairing,
sessions, account controls and event transport. this contract does not claim
that the portable installer already implements the complete wizard.

## default experience

connecting telegram normally includes incoming events and task continuation.
the installer must not stop after a successful history read and call telegram
fully connected. an explicitly selected search-only mode may finish with reads;
its status must say that background replies are not connected.

use the person's own account and existing accepted provider. reuse verified
read/event capabilities when available. some providers need an independent
event session; others provide both through one connection. do not impose extra
logins when the actual provider already supports verified event delivery.

the person gets one guided setup in their existing client:

1. identify the account and a persistent provider host reachable when the chat
   client closes. a local stdio connection alone does not establish that route.
2. complete the provider's qr or code login. if its event session needs a
   separate login, continue directly to it in this same setup.
3. when 2fa is required, request the one missing action through a secure input
   or the person's approved credential reference. resume the same attempt;
   do not leave a hidden terminal waiting for a password.
4. start event intake, verify the account and bind the chosen test peer and
   reply class. ordinary replies and explicit assistant invocations are
   different event contracts; a healthy invocation hook is insufficient.
5. verify a real incoming message through event intake, a durable task wake
   and a useful result through the intended client. then close that client,
   restart the receiver and verify recovery without duplicate effects.

use the provider's accepted test route or a consenting participant. do not
contact unrelated people for an installation probe. synthetic events and
source-backed recovery tests are useful evidence, but must not be reported as
a newly observed live telegram arrival.

the agent prepares the remaining work before asking for a code or 2fa action,
and checks the resulting authorization immediately. sessions and resolved
credentials stay in the person's runtime; never in chat drafts, logs, a kit
or version control. pairing does not expand messaging action authority.

## readiness is capability-specific

| capability | evidence required |
| --- | --- |
| read | expected account, one useful source-backed read |
| incoming events | authorized transport, expected account and peer scope, observed ordinary incoming message |
| task continuation | subscription bound to the same task, event consumed and processed, useful result delivered |
| recovery | same task and cursor survive restart; missed replies recovered; repeated delivery does not repeat the effect |
| actions | separately granted targets and operations, provider action guards and independent readback |

the default messaging/follow-through setup is `ready` only after all of its
required read, incoming-event, continuation and recovery checks pass. action
permissions remain separate; successful read/event setup grants no sending
rights. unrelated optional modules do not block these checks.

status must expose each component and the remaining user action in plain
language. for example: "message search works; receiving new replies still
needs your telegram login." use `needs_login`, `needs_2fa`, `verifying`,
`ready`, `unavailable` or `not_verified`; a running process is not `ready`.

evidence records identify the installation, provider version, account, event
class, peer scope, task/subscription, transport generation, cursor, observed
time and processed/result receipts. retain private content locally. a tools
catalog, an old receipt or a replay alone cannot establish current health.

## ongoing behavior

before handing off a reply-dependent task, bind the required reply class to
its real owning task. register before asking when possible; recover any reply
in the admission gap from the original conversation. a receiver authorization
does not authorize watching every chat or accepting every incoming instruction.

if authorization, connectivity or processing fails, mark that capability
unavailable and wake its responsible task once per outage. retain the cursor,
the original task and unknown effects. unchanged retries must not restart the
model, spam the person or claim progress. a terminal authorization failure
must park for the guided login action instead of an endless service restart.

the plugin must not promise automatic follow-through while this path is
unavailable. preserve independent read access with its narrower status. on
recovery, process the missed replies once and resume the existing task; do not
create a second coordinator, replace the original request or repeat a message
whose result is unknown.

## implementation and release boundary

the provider implements auth and event health. the universal plugin composes
those checks with the selected coordinator and return route, exposes the
remaining input and prevents a false complete/ready claim. provider action
guards and installation-local credentials remain in their current owners.

apply this contract to onboarding instructions, the setup/profile registry,
live module status and release acceptance. a documentation update alone is
`contract_defined`, not `wizard_implemented` or `recipient_accepted`.
independent delivery requires one consenting recipient to complete this flow
with their own account, then pass late-reply, restart and duplicate-delivery
checks through the same pinned package. maintainer deployment evidence cannot
stand in for that recipient's result.
