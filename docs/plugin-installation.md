# install one aiki connection

the recipient kit contains the shared mcp entry, module setup and a versioned
installer. it connects to existing provider services; it contains no account
sessions, private context, clinical records or personal deployment addresses.
providers keep their own setup, credentials and action controls.

the archive also includes portable skills and an agent entry for integrating them
with the recipient's personal instructions. follow the
[behavior and permission contract](behavior-and-permissions.md): tools, loaded
instructions, authority and an accepted useful scenario are distinct parts of setup.

for chatgpt or claude apps using this installation from a macbook, follow
[app hosting](app-hosting.md). a local client configuration does not connect
an independently hosted app to that machine.

## first installation

requires python 3.11+ with venv/pip, linux or macos. install in a separate private
directory. the installer downloads declared python dependencies into that
directory; it does not change your agent client's configuration automatically.
from the extracted kit:

```sh
python3 plugin_install.py subscribe --channel ./channel.json
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki client-config
```

give the resulting mcp server entry to your existing client. it has one name,
`aiki`, and a stable absolute launcher path. an initial empty catalog is expected
until a selected account provider is connected.

your agent can perform these steps from the kit's `AGENTS.md`. account pairing
or oauth stays with the account owner and the provider's normal procedure.
connecting an agent is not permission to read every account or act on it.

## load shared skills

the kit includes the shared skill files under `skills/`. after installation,
list the current copies for your agent:

```sh
~/.local/share/aiki/bin/aiki skills
```

the same connection exposes `aiki_guidance` for local and remote clients. call it
without arguments to list shared skills, then with `skill` set to the relevant
name to read its entry and references. the response carries the package version
and content hash. retain that hash as `known_sha256` on a later check to avoid
reloading unchanged text. the server's initialization instructions identify this
route; personal profiles and provider state are never returned by it.

for shared setup and agent handoffs, load `conversation-coordination` through
that tool or from the local list. point the agent to the active release's file instead of copying it into
a personal profile. keep custom instructions and skills in your own project.
updates and rollback select the skills shipped with the active wheel. an
existing installation needs the installer from this kit once to accept wheels
that bundle skill files. then keep using its normal update and rollback commands.

## add a provider behind the same entry

first use the selected provider's own installation recipe and your own account.
for telegram, `python3 tools/telegram_install.py install` from an aiki checkout
prepares the bundled component and writes its binding; see
[telegram component](telegram-component.md).
write a binding containing only its trusted launcher or endpoint and credential
reference. an existing remote mcp example:

```json
{
  "transport": "http",
  "url": "https://your-provider.example/mcp",
  "bearer_env": "YOUR_PROVIDER_BEARER"
}
```

the bearer value is injected by that installation's credential runtime into the
aiki process. it is not stored in the binding or pasted into an agent conversation.
stdio providers use `transport`, `command` and `args`; reuse the authorized
launcher. a module binding cannot silently be replaced with another route.

```sh
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki connect telegram --provider /private/telegram-provider.json
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki status
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki doctor telegram --timeout 15
```

the command imports the provider's exact explicitly read-only tools. writes are
not enabled by default. an operator can select an exact write tool with
`--write-tool TOOL_NAME`; its original confirmation parameters and provider policy
still apply. a catalog import is not a verified account operation.

`doctor` probes selected enabled provider catalogs independently, with bounded
concurrency and timeout. it reports catalog latency without invoking tools or
printing provider errors that may contain private values. disabled modules are
not started. with no module argument it probes the configured enabled modules.
account, useful read, incoming events, continuation and recovery remain explicitly
unverified by that catalog probe. `status` only reads local enablement.

normal telegram activation follows the [activation contract](telegram-activation.md):
read, ordinary incoming events, same-task wake, result and restart/deduplication.
search-only is an explicit narrower mode. the current kit does not yet implement
the complete provider-owned login and event acceptance wizard.

adding another module uses the same command with its own name and provider
binding. the existing mcp session discovers it through `infra_discover` without
another aiki connection. new tool schemas get revisions; existing dispatch and
provider operation identities survive. turning a module off retains its state:

```sh
~/.local/share/aiki/bin/aiki --home ~/.local/share/aiki disable telegram
```

## one update channel

the supplied local `channel.json` pins the wheel and sha-256. a maintained channel
can instead be a trusted https url; its wheel stays on that same origin, with
no redirects or credentials in the url. publisher identity/trust is established
when choosing the channel. a hash detects a changed artifact; it does not make
an arbitrary publisher trustworthy.

```sh
python3 plugin_install.py subscribe --channel https://your-release.example/aiki/channel.json
python3 plugin_install.py update
python3 plugin_install.py rollback
```

these commands use the default aiki home; pass `--home PATH` before the command
when using a different one. subscribe records the selected channel and installs
its pinned artifact. update installs into a new release directory, checks startup
and changes the stable launcher only after success. rollback selects the previous
accepted release. config, module policy, dispatch ledger and task references stay
outside release directories. no periodic job or paid subscription is created.

adding a provider is visible to an existing mcp process. changing python runtime
code takes effect on its next process start; existing sessions remain on their
current release until reconnected. an already running operation is not restarted
by update or rollback. only state schema 1 is supported by this installer;
future incompatible migrations need an explicit migration path.

## useful acceptance

check a known permitted read against its source. add a second permitted module
without replacing the connection. check a denied action stays denied. restart
the client and recover the same operation receipt. update and roll back while
checking the same configuration, permissions and ledger.

unattended task completion additionally requires a task provider, an accepted
coordinator, source wake and result delivery. this entry package does not install
that entire background system. an agent can use it with a ready host's native
execution or connect an accepted task module behind the same entry.

the `--offline` installer option is for explicit operator/test environments: it
reuses that python interpreter's installed dependency directories and does not
contact a package index. ordinary recipient acceptance uses the default isolated
dependency installation.

## build a private review kit

in the owning agent-connectors source checkout, use a development interpreter
with hatchling installed:

```sh
python3 scripts/build_aiki_plugin.py --output /private/aiki-plugin-0.1.1
```

this creates the narrow wheel, pinned local channel, standalone installer,
agent entry, guide, file hashes and a tar archive. output must be empty. it does
not publish or include provider implementations. the kit is prepared for private
acceptance; it does not change the license or release status of the source runtime.
