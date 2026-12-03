# portable shared skills

this delivery contains five generic packages under `skills/`:

- `outcome-continuity`: preserve the goal, task/operation identity and useful
  continuation, with evidence appropriate to the actual outcome.
- `attention-and-authority`: recover prior authority, act on available work and
  ask only for a consequential missing decision, without inventing a risk budget.
- `reality-learning`: turn an episode into a technical improvement, contextual
  recipe, general principle or private preference, keeping raw evidence private.
- `assistant-communication`: introduce the assistant once when needed, continue
  established conversations and retain the correct owner's assistant signature.

- [`conversation-coordination`](../skills/conversation-coordination/SKILL.md):
  use short handoffs in shared chats, warm replies to people and bounded exchanges
  between agents. load it before the first shared setup or support conversation.

each folder has a `SKILL.md` entry. use a compatible agent's normal skill loader
or explicitly supply the entry for a task. the catalog planner does not install
these packages. the recipient kit bundles the same files, and `aiki skills`
lists the installed files. `aiki_guidance` reads the same packaged instructions
through MCP, including references, with a package version and content hash.
remote clients can load them without access to the host filesystem. initialization
points to this tool; the current client must still apply the returned guidance. the adopter's personal policy, budgets, source
context and provider confirmations still apply.

the recipient connection archive also includes these skill entries. its agent
entry asks the installer to link them from the existing personal `AGENTS.md` and
verify loading in each actual client. personal identity and style remain outside
the shared folders. updating the mcp runtime alone does not load a skill into an
already running conversation.

these are newly authored portable instructions. the maintainer's larger personal
skills and case memory keep their private owners and are not copied wholesale.
the [learning example](../examples/learning-record.json) is synthetic, not a claim
that the packages have been independently accepted in every agent client.
