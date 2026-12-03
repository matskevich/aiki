# transfer the working behavior, not just tool access

an aiki installation includes the agent's working instructions and a chosen
permission scope as well as connectors. an installed mcp entry, a reachable
catalog and a successful read do not establish delegated messaging or unattended
follow-through. use this contract for recipient kits and release acceptance.

## which layer owns the behavior

| layer | responsibility | useful evidence |
| --- | --- | --- |
| owner's personal profile | owner and assistant identity, signature, language, ordinary action policy and explicit limits | local profile retained outside shared releases |
| portable skills | act under existing authority, introduce the role once, preserve the task, interpret new evidence and ask only for a missing decision | skills actually loaded by the current agent; next useful reply behaves accordingly |
| telegram provider and its launcher | account/session, exact targets, operation policy, preview, confirmation, process guard and send deduplication | live account/policy, accepted authorized send and independent readback |
| aiki connection | expose selected tools behind one entry, retain provider schemas, grants and dispatch receipts | configured read/write tool lists, current discovery and accepted provider call |
| agent client | load instructions, expose tools and apply its own execution/approval controls | observed behavior in each intended client; a local configuration is insufficient |
| task/event runtime | keep a delegated outcome, observe the right reply, resume the same case and deliver a result | ordinary late reply after client close and restart, without duplicate actions |

the common recipient archive bundles `assistant-communication`,
`attention-and-authority`, `outcome-continuity`, `reality-learning` and
`conversation-coordination`, including
their supporting references. its `AGENTS.md` points the installer to those files.
the installer integrates them with the recipient's existing personal agent entry;
it must not replace their instructions, identity or account policy with the
maintainer's private profile. the installed `aiki skills` command lists the active release's entries; copying
a shared folder into a client-specific loader also requires refreshing that copy
on updates. a running client must explicitly load changed instructions.

## source audit and remaining implementation

the common-entry audit follows `aiki_plugin.connect/status/diagnose`,
`capability_service.CapabilityRuntime.invoke`, the recipient builder/installer
and the selected provider's own action policy. these are different enforcement
points; a conversational instruction cannot change a server-side permission.

| critical part of delegated work | what travels in the release | what still needs installation acceptance |
| --- | --- | --- |
| existing authority survives an attempt | attention-and-authority plus the exact-target recipe | the selected provider/launcher can configure the permitted target without another owner question |
| the assistant is identifiable | assistant-communication and a separate personal profile | active client loads it; established-chat and first-contact behavior are observed |
| selected writes work and denied writes stay denied | explicit write-tool import, current grants, dispatch receipts and configured-tool diagnostics | actual account/target policy, client prompts, preview, send and readback |
| a later reply advances the original outcome | outcome-continuity and the telegram activation contract | durable task provider, receiver, ordinary-reply subscription and same-case wake are connected |
| a real question reaches its owner and the answer returns | exact task/question identity and the accepted return-channel requirement | the recipient's notification/reply adapter; the maintainer's personal portal is not bundled |
| failures do not require a new mandate | preserved operation identity, permission checks and recovery contract | restart, missed-reply recovery, no repeated unknown sends and a usable result |
| improvements reach future recipients | reality-learning, versioned skills and hashed nested kit contents | personal preferences stay private; updated instructions are reloaded by each real client |

renewing an agent-owned attempt or lease is different from increasing an owner's
spending or access limit. provider rate limits remain provider limits. each
recipient chooses their own policy and credential storage; the release does not
copy the maintainer's quotas, private context, credentials or standing mandates.
speech, phone control and additional domains are optional capabilities rather
than a substitute for this first accepted text-based workflow.

## sending without a second permission question

example mandate: “send this report to sam in our setup group”. recover the exact
account, group, content and scope from the current request. if a technical
recipient entry is missing, use the provider's supported scoped configuration
under that mandate, then perform preview, exact process confirmation, send and
readback. the agent handles that machinery. it does not ask the owner to repeat
the same permission or a backend magic phrase.

one send does not authorize an unlimited recipient list or recurring work.
an explicit ongoing mandate for the same group can support a retained entry,
with its source and limits. changed recipients, money outside the mandate,
personal login and unknown external effects retain their real boundaries.
externally controlled policy denials cannot be converted into technical setup.
see [the target-policy recipe](../skills/attention-and-authority/references/messaging-targets.md).

this is not an unrestricted execution switch. keep account binding, target
policy, original provider confirmations, idempotency and independent readback.
a provider confirmation and a client approval prompt are different controls;
a skill cannot override a client's restrictions. reduce unnecessary prompts
through the supported configuration of that actual installation.

## choose and show the actual scope

an explicitly requested search-only setup can finish with accepted reads and a
clear statement that sends and background replies are not connected. for a
messaging task, import the exact supported write tools through `--write-tool`,
recover the owner's target authority and verify the provider's action policy.
do not silently finish the messaging setup at a read-only milestone.

`aiki status` and `aiki doctor` report configured read and write tool names.
`provider_action_policy=not_verified` is deliberate: published tools do not prove
a current provider grant, an allowed recipient or a successful action. doctor
also leaves account, incoming events, continuation and recovery unverified until
their own tests are observed. new modules retain separate permissions.

## minimum recipient release gate

1. the real client loads the bundled skills and personal identity. the next
   useful reply in an established chat has the right signature without another
   introduction. use a local draft to check first contact; do not message a
   stranger just for an installation test.
2. on a consenting setup chat, an authorized ordinary send completes without a
   second user permission question. account/target checks, provider preview and
   confirmation still run. a genuinely unauthorized target remains denied.
3. an ordinary reply continues that same saved case. close the client, restart
   the receiver/worker, recover any reply in the gap and deliver one result.
   repeated events and uncertain sends cannot produce duplicate effects.
4. update and rollback preserve the personal profile, explicit authority,
   provider target policy and pending case state. revocation stops subsequent
   use. the generic kit contains no maintainer sessions or private correspondence.
5. accept the scope from the intended recipient's actual client and account.
   source tests, a sealed archive and an operator deployment are separate
   receipts. a portable contract does not establish an implemented login wizard,
   hosted oauth, speech or whatsapp write parity.

these gates define the public deliverable. the bundled skills and local tool
selection diagnostics are implemented; independent completion of the full
recipient scenario remains a release acceptance requirement. raw installation
feedback stays in its originating private case. promote only reviewed generic
instructions, source changes and synthetic evidence through the normal release.

keep the source-to-recipient adoption receipt in the originating case, including
the actual client's reload and next observed behavior. the existing learning
ingress captures friction during the task; its existing review handles extraction.
the [development model](development-model.md) owns promotion, and the
[recovery guide](recipient-recovery.md) owns the recipient/operator handoff.
