# setups: from message context to delegated outcomes

product proposal, 2026-12-02. these are scenario bundles and development stages,
not a list of already installable releases. consult [current scope](../CURRENT.md)
and the [component catalog](../registry/components.json) for actual availability.

## one plugin, different capability profiles

aiki has one universal plugin entry. these setups describe progressively enabled
capabilities behind it. the recipient keeps the same connection when we add
whatsapp, tasks, the coordinator or a later service. a ready agent can be the
client of this plugin; recommend its native tools alone when they already meet
the need. client-specific adapter work and checks belong to our engineering.
see [universal plugin](universal-plugin.md) and [ready agents](ready-agents.md).

## what the person chooses

choose what to delegate, then connect the smallest sufficient set of pieces.
each setup card explains the useful result, three example requests, requirements,
effort, permission boundary, readiness and one acceptance scenario. the existing
or chosen ready agent connects once to aiki; new profiles reuse that entry.

the first user should reach a useful result before operating a permanent server.
the flagship outcome is an assistant that finishes a delegated conversation after
the user closes their client. its operational requirements make it a later step.

## three dimensions of growth

- execution: answer now → act now → wait and resume → operate other devices.
- reach: telegram → optionally whatsapp, calendar, documents, email or websites.
- authority: read → prepare → perform a scoped action. installing another
  connector does not silently increase authority.

execution defines the ladder below. reach is a set of optional branches.
speech and conversation style are interface choices, not compulsory higher tiers.
the labels describe capabilities, not pricing plans or claims of readiness.

## the setup ladder

| setup | requests a person can make | minimum additions | complexity and acceptance |
| --- | --- | --- | --- |
| 1. find and prepare | find the file someone sent; recover the last agreement; draft a reply using that conversation | existing/ready agent + aiki plugin with messaging reads and source-aware instructions | bounded account access; no permanent worker required; a useful answer with message sources and explicit coverage |
| 2. act in the conversation | send the approved answer; send a requested file; ask two named people a specified question | same plugin, guarded messaging actions and recipient's assistant profile | external effects and exact account/recipient binding; one verified action with a clear role and no duplicate |
| 3. own the follow-through | collect replies and produce a brief; collect meeting windows; wait for requested materials and assemble them | same plugin, task module and a selected native or aiki coordinator, incoming events and result delivery | unattended execution, hosted or self-operated; close the client, restart the worker, receive a late reply and get the result without a manual wake |
| 4. complete across services | turn agreed windows into a calendar event; combine messages and documents into a brief; prepare an email with the requested attachment | selected connectors and compatible scenario recipes; setup 3 only when asynchronous continuation is needed | more accounts, source freshness and cross-service effects; verify the final event, artifact or delivery in its destination |
| 5. act on sites and devices | prepare a booking on a website; complete an authorized form; arrange an order in a mobile app | authorized browser or android executor; durable coordination for long tasks; payment route only for paid actions | host/device availability and harder recovery; verify real destination state and reconcile uncertain effects before retry |

setup 2 can complete immediate actions without a background coordinator. asking
someone a question is not a promise to follow up: only setup 3 owns the later
response. collecting meeting windows does not imply access to a calendar.
setup 4 is a family of compositions; it is not a requirement to install every
office connector. a browser read may also be useful with setup 1; setup 5 describes
the harder outcome of acting through a site or device.

## one evolving example

use the same synthetic case to explain what each addition buys:

1. "what questions did people raise about the next meeting? give sources."
2. "ask these two people for the questions they want covered."
3. "collect their replies by the stated time and return a grouped agenda;
   mark missing replies." the task survives a closed client.
4. "save the agenda in this document and create the agreed calendar event."
   these actions require their respective connected services and authority.
5. "prepare the venue booking on this site." a paid booking additionally
   needs an authorized budget and accepted payment route.

each step has a useful endpoint. earlier steps remain useful if the person never
adopts the next one. no step implies invitations, purchases or recurring spending
beyond the actual request.

## optional additions

ready specialist agents attach through the same plugin with their own role and
permitted context. [health and care-case profiles](agents-and-domains.md) are
optional domain access, not a higher universal permission tier.

| module | earliest useful setup | what changes | independent boundary |
| --- | --- | --- | --- |
| whatsapp reads | 1 | include another conversation source | own account, history coverage and freshness; write parity is not established |
| whatsapp actions | 2, once packaged and accepted | perform a permitted conversation action there | provider action policy, identity, confirmation and readback |
| calendar | 1 for reads, 2 for immediate event actions | recover plans or create an agreed event | availability and invitation status are distinct facts |
| documents/email | 1 for reads/drafts, 2 for actions | use sources and deliver artifacts | exact operation and recipient access must be accepted |
| speech input | 1 | dictate a request or process a voice message | transcription provider, media transport, names/numbers and cost |
| spoken replies | 1 | receive a generated audio response | synthesis provider and actual audio delivery |
| telegram invocation | 1 for immediate requests, 3 for follow-through | call the agent in an admitted chat | dialogue adapter, caller/thread binding, execution and return route |
| project context | 1 | retrieve previous decisions and preferences | source-backed retrieval; private context remains installation-local |
| capability catalog | core of the single entry | discover new service operations behind the existing connection | metadata and routes do not supply account permission |
| external task board | 3 | view or update the same canonical task | a projection with defined update semantics, not another executor |

reuse a recipient's working integrations. adding whatsapp must not discard an
accepted telegram setup. the same intent entering through two channels keeps one
task identity. assistant style is configured once, with channel-specific rules;
it is separate from audio generation and from permissions.

## architectural product units

1. connector: operations over one service, owned and versioned by its provider.
2. working skill: instructions for using operations and checking outcomes.
3. runtime block: durable work, continuation and delivery when required.
4. setup recipe: a versioned combination that promises a specific scenario.
5. personal configuration: the recipient's accounts, role, sources and limits.

the universal aiki plugin is the delivery unit. it exposes the common tool entry
and instructions; profile activation connects selected modules. it does not by
itself authenticate a provider. compatible client adapters share this product.
keep the service-side contracts stable rather than creating a separate runtime
for each client or recipient.

the first unattended setup may place coordinator, worker and event reader on one
always-on host. server-to-device delegation becomes necessary when the scenario
requires that device. it is not a prerequisite for telegram search or writing.
model calls happen for useful decisions; waiting uses events or bounded source
checks. the package must state model access and operating cost assumptions.

the coordinator owns goal, authority references, task identity, pending effects
and continuation. providers own their sessions and operation receipts. personal
and domain sources own their facts. a task board and chat status show projections.
an uncertain action is reconciled at its provider before another attempt.

## proposed setup package

the package contract is proposed; a manifest is not an implemented installer.
each deliverable should include:

- a setup card with supported outcomes, examples and explicit exclusions;
- a short `AGENTS.md` with the exact starting recipe and continuation route;
- pinned artifacts, compatible versions and required versus optional modules;
- supported host/client, credentials references, state location and permissions;
- setup checks that report missing dependencies without changing unrelated work;
- a synthetic scenario, an outcome check and relevant recovery checks;
- update, rollback, stop and removal instructions that preserve personal state;
- readiness and release evidence for that particular bundle.

readiness is tracked per card: described → source checked → packaged → accepted
on an independent installation → preview delivered → stable. account authorization
and source freshness remain installation-local. these labels are a proposed
reporting vocabulary, not a new running release system.

## what to build first

**first delivery target: the universal entry with its messaging profile.** use
the existing gateway/catalog and messaging providers, one supported client adapter
and a reusable guide. begin with one connected account and a read; telegram and
whatsapp are modules of that same package, not separate products. prove a real
request such as finding a previously shared file or recovering an agreement.
record coverage and sources. keep account connection as the human's necessary
step; the recipe should handle the technical wiring in the recipient's agent.
do not require a vps, task board, browser, speech service or a full history import.

**next target: setup 2, a scoped action.** enable it in the same plugin profile. add the
recipient's communication profile and provider action recipe. test one requested
action and independent readback, retaining all required action controls. a draft
remains useful until the action route is accepted.

**flagship development target: setup 3, collect replies after a pause.** enable
the task profile behind the same entry. reuse an accepted host coordinator where
sufficient, or package our existing coordinator as the task module. the minimum
complete slice is one source, one task, one functioning wake route and one result
delivery channel. accept a late reply after worker restart, duplicate event
delivery, cancellation and reconciliation of an unknown send. do not add another
task tracker or second device before this slice works.

**after that: choose one branch from an actual unmet scenario.** a calendar
composition is useful when scheduling is the bottleneck; whatsapp is useful when
the needed conversation lives there. recipient feedback informs our roadmap
without automatically committing us to a custom integration or another module.

the recipient and their agent own local integration and acceptance. we own our
component's advertised schema, package, recipe and compatibility defects.
internal release tests do not become repeated assignments to a friend.
see [friends scope](friends.md).

## how to develop and deliver

develop generic cards and recipes in the owning aiki source, provider changes in
their providers, and private feedback in its originating case. prepare reviewed
early releases for `aiki-friends`, then selected stable material for public aiki.
verify actual recipient access before calling a private delivery usable.
this proposal authorizes no release, invitation, account access or installation.

before calling a setup repeatable, aim to observe the same recipe on two
independent installations. measure first useful result, human interventions,
continuation and duplicate effects, model/host cost and recovery burden. report
the actual sample and unknowns. this is a target gate, not achieved evidence.

today the public telegram provider supplies the first implementation entry.
private implementations inform later setups, but independent bundle packaging,
client compatibility and useful recipient acceptance remain separate work.
