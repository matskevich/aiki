# ready agents and the aiki plugin

research snapshot: 2026-12-02. no product account, purchase or end-to-end
integration was exercised in this review. distinguish vendor documentation,
first-person reports, announced direction and our product inference. prices,
regional availability and a recipient's actual access need a fresh check when
preparing that installation. private conversation evidence stays outside delivery.

## product decision

offer one universal aiki plugin. the person can use a ready agent as its client;
telegram, whatsapp, tasks and later services grow behind that same entry.
recommend a ready product alone when it already completes the intended outcome.
add aiki when it supplies a missing capability. operate an additional coordinator
only when the required continuity is not already provided by the chosen host.
these are three compositions of one product, not separate connector products.

## grok bot

documented shape: a persistent cloud computer, connected apps and multiple bots.
the computer and its files/sign-ins are shared among a user's bots, so bot names
are not account-isolation boundaries. closing the laptop does not stop cloud
work. this makes it a plausible host for aiki tools without another personal
server for reasoning. [computer and apps](https://docs.grok.com/grok-bot/computer-and-apps).

what people report liking: personal administration and concrete errands.
daria littlefield describes separate bots for subscriptions/refunds, research,
travel and calendars after two weeks of use. thomas hall describes splitting
personal work by domain. these are self-selected accounts, not a measured success
rate or evidence that every user needs a fleet of bots.
[littlefield, 2026-10-05](https://www.donotchurn.com/p/running-my-admin-on-grok-bot),
[hall, updated 2026-11-29](https://thomasphall.github.io/posts/grok-bot-personal-life/).

recent direction: the november 30 release adds event-triggered routines,
filters, bounded routine purchases and further collaboration features.
this is vendor-reported shipped behavior, not just a future roadmap.
the product is absorbing durable automation and execution; do not position
background work itself as unique to aiki.
[changelog](https://grok.com/product/bot/changelog).

extension facts: official documentation describes remote http/sse and command
connectors, oauth and bearer authentication, tools and plugin skills. a command
runs on the bot's computer, not automatically on the user's laptop. prompts and
sampling are not exposed as universal substitutes for skills. the mcp page,
updated november 27, does not support generic resource subscriptions; built-in
event routines do not prove that any new telegram connector will wake a bot.
[mcp support](https://docs.grok.com/grok-bot/mcp),
[skills and routines](https://docs.grok.com/grok-bot/skills-routines-and-automations).

recommendation, as an inference: a strong first host candidate for a person who
wants ongoing personal admin and accepts a managed cloud computer. give them
the aiki entry, not a new server architecture. our internal acceptance must cover
discovery, their account, a read, a guarded action and the result/wake path.
no grok-to-aiki installation is claimed by this research.

## muse

documented shape: meta's personal agent with its own secure virtual machine,
browser and connected apps, reachable in its app or whatsapp. the current site
emphasizes email, reservations, shopping and calendars. these are vendor claims;
whatsapp as an interface to muse does not itself establish access to a person's
whole whatsapp history.
[launch, updated 2026-11-10](https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/),
[current product entry](https://muse.ai/).

first-person useful episodes include recovering from disrupted travel and using
inbox context for local plans. lauren shirreff's november 29 account also reports
a ticket-selection error: a queue-jump reservation was mistaken for admission.
the same account illustrates why a useful suggestion and a completed booking
need different acceptance. it is one journalist's experience, not a reliability
benchmark. [first-person report](https://www.aol.com/articles/let-ai-run-life-24-070000000.html).

direction: meta has expanded the product into small-business tasks and business
connectors. the november 13 poppy release describes a protocol for agents to
interact with businesses through sites, apis/mcp or business agents. distinguish
its supported mechanisms from individual examples described as coming later.
[small business](https://about.fb.com/news/2026/09/introducing-muse-small-business/),
[poppy announcement](https://muse.ai/blog/poppy-personal-agent-protocol).

extension boundary: the connector platform specifies submission/review,
end-to-end useful tasks and read/write/sensitive-write permission classes.
that is evidence for an extension route, not proof that arbitrary personal mcp
servers can be pasted into every consumer account. business discovery through
poppy is also different from a personal connector's installation.
[connector guidelines](https://platform.muse.ai/docs).

recommendation, as an inference: consider the native product first for supported
everyday errands and meta-connected work. the same aiki plugin remains the
intended extension product; adapting its delivery to this platform belongs to
our engineering backlog. do not make a friend assemble that adapter or promise
that it has shipped.

## wabi

the official entry emphasizes organizing life, group trips, bookings and moving
between computer and phone. its terms describe scheduling, reminders, research
and requested purchases. these are positioning and service scope, not observed
completion of those tasks in this review.
[product](https://wabi.ai/), [terms](https://wabi.ai/terms).

recommendation, as an inference: include it as a ready-product candidate for
shared planning and lightweight personal organization. the exact scenarios,
extension surface and account availability still need evidence. do not reuse
an mcp page from a similarly named domain as proof about this product.

## what this changes in aiki

the choice is the result and the preferred agent. the delivery unit is always
one aiki plugin with progressively enabled capability profiles:

| composition | when useful | what aiki contributes |
| --- | --- | --- |
| ready agent alone | its native tools complete the task | explain the bounded use case; no unnecessary component installation |
| ready agent + aiki plugin | the missing piece is telegram, whatsapp or another service | one stable entry, account connections, source-aware skills and guarded operations |
| ready agent + aiki task module | native continuity cannot cover this task/source | one canonical external task and explicit handoff/result route |
| own agent + the same aiki plugin | the person needs their existing client or control over hosting | the same interface and optional task runtime, with its operating burden stated |

one task has one accountable coordinator. a host can use our tools within its
native task, or delegate an outcome to our coordinator and observe that same task.
two agents must not independently follow up, send or buy for the same intent.
connecting a messaging tool, receiving a webhook and resuming a task are distinct
mechanisms; our package must integrate them without exporting wiring work to the
recipient. [plugin architecture](universal-plugin.md).

## next development decisions

the [peer component review](peer-components.md) adds reusable backend candidates
to this host/product matrix. a ready agent and a selected peer backend can both
participate through the same aiki connection.

1. package the existing stable discovery/dispatch entry as the single aiki
   connection, with messaging capability profiles and the recipient's accounts.
2. use grok bot as the first ready-host integration candidate because its public
   custom-mcp interface is documented; run its integration acceptance internally.
3. keep muse and wabi in the same product matrix; their delivery adapters are
   our work when selected, not separate products or new assignments to friends.
4. prioritize a useful conversation-to-action case, then a late-response case.
   compare saved human work, follow-through, cost and recovery with native tools.
5. keep market observations dated. a vendor adding a capability can remove our
   need to supply that module while the same aiki entry remains useful elsewhere.

private praise is a reason to investigate a scenario, not a public endorsement,
permission to quote a person, or evidence that a connector works. no outreach,
subscription or recurring market-monitoring job is created by this snapshot.
