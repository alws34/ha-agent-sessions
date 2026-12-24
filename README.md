# Agent Sessions for Home Assistant

[![Validate](https://img.shields.io/github/actions/workflow/status/alws34/ha-agent-sessions/validate.yml?branch=main&style=flat-square&label=tests)](https://github.com/alws34/ha-agent-sessions/actions/workflows/validate.yml)
[![CodeQL](https://img.shields.io/github/actions/workflow/status/alws34/ha-agent-sessions/codeql.yml?branch=main&style=flat-square&label=CodeQL)](https://github.com/alws34/ha-agent-sessions/actions/workflows/codeql.yml)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/alws34/ha-agent-sessions/badge)](https://scorecard.dev/viewer/?uri=github.com/alws34/ha-agent-sessions)
[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5?style=flat-square)](https://hacs.xyz/docs/faq/custom_repositories)
[![Release](https://img.shields.io/github/v/release/alws34/ha-agent-sessions?style=flat-square)](https://github.com/alws34/ha-agent-sessions/releases)
[![License: MIT](https://img.shields.io/github/license/alws34/ha-agent-sessions?style=flat-square)](LICENSE)

Start, stop and resume **Claude Code** and **Codex CLI** sessions on your servers from Home Assistant.

- One integration entry per server; add as many servers as you like.
- Sessions run in Herdr when the server has herdr-core (`hc`), so they show in the Herdr app
  (one space per folder), or else in GNU `screen`. Either way they keep running when you close the dashboard, and you
  can attach to them (`hc attach`, `screen -r`) or continue them in the Claude app (`--remote-control`).
- Claude Code and Codex sessions already running in Herdr terminals or screens are listed too, and can be stopped.
- A bundled dashboard card: one slide per server, running sessions with **Stop**, recent sessions with **Resume**, and
  **New session** with a checklist of command-line flags (defaults per server).
- **Move a session between servers**: pick a Claude Code session from any server and continue it on another one.
- Home Assistant reaches each server over SSH with its own key, which can **only** run the Agent Sessions agent.

## Requirements

On each server:

- Linux with `python3` (3.9+), an SSH server, and herdr-core (`hc`) or GNU `screen`.
- `claude` (Claude Code) and/or `codex` (Codex CLI), installed and logged in for the user that will run the sessions.

In Home Assistant: 2026.9 or newer, and [HACS](https://hacs.xyz).

## Install

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/alws34/ha-agent-sessions` as an **Integration**.
2. Install **Agent Sessions** and restart Home Assistant.
3. **Settings → Devices & services → Add integration → Agent Sessions.**

## Add a server

1. **Server details.** Name, host, SSH port and the user the sessions run as. The last field, *Home Assistant address
   as seen by the server*, is detected for you; the server only accepts Home Assistant's key from that address.
2. **Authorize Home Assistant.** Home Assistant creates an SSH key for this server and shows a command filled in with
   your host, user and address, for example:

   ```bash
   sh -c 'f=$(mktemp) || exit 1; if curl -fsSL "$1" -o "$f" && echo "$2  $f" | sha256sum -c --status; then bash …' sh \
     https://raw.githubusercontent.com/alws34/ha-agent-sessions/v0.3.0/agent/install.sh <installer sha256> \
     v0.3.0 10.0.0.2 'ssh-ed25519 AAAAC3Nza… home-assistant-agent-sessions' <agent sha256>
   ```

   Run it on the server as that user. It downloads the installer from the release tag, checks it against the SHA-256
   this release of the integration expects (and the installer checks the agent the same way), so a moved tag or a
   cut-off download never runs. It installs the agent to `~/.local/bin/agent-sessions` and adds one line to
   `~/.ssh/authorized_keys`:

   ```
   from="10.0.0.2",command="/home/dev/.local/bin/agent-sessions",restrict ssh-ed25519 AAAAC3Nza… home-assistant-agent-sessions
   ```

   Nothing else is changed. [Read the script](agent/install.sh) first if you like.
3. **Confirm the server's identity.** Home Assistant connects and shows the server's host key fingerprint. It should
   match the `ED25519` line the installer printed. From then on Home Assistant refuses to connect if the key changes.

Repeat for each server.

## The card

The card is loaded automatically; add it from the card picker (**Agent Sessions**) or in YAML:

```yaml
type: custom:agent-sessions-card
# optional (the card editor sets these for you):
recent: 3                      # recent sessions shown before "Show more" (default 3)
order:                         # servers in this order first; the rest by their Position option, then name
  - sensor.workstation_sessions
hide:                          # servers this card doesn't show
  - sensor.laptop_sessions
```

The older `entities:` list still works: exactly those servers, in that order.

- **‹ ›**, the server chips, or a swipe switch servers. The card remembers the server you picked (per browser or
  phone), so it opens on it again after you change views or reopen the app.
- A **green dot** next to a server's name means Home Assistant reached it on the last check; **red** means it couldn't
  (the reason is shown on its slide).
- **■ Stop** asks first (can be turned off per server), then closes the session's Herdr terminal or screen.
- **▶ Resume** starts the session again in a new Herdr terminal or screen, in the folder it ran in, with exactly the flags the resume
  dialog would start with: that server's defaults from its options.
  Sessions that are already open (in Herdr, a screen, a terminal or the desktop app) are not offered, and the agent refuses
  to resume them twice.
- **+ New session** opens the checklist: tool (if the server has both), folder (favorites or any path), optional
  name, and the flags. The bottom of the dialog shows the exact command the server runs; the session gets what the
  dialog shows ticked, with the values it shows, and nothing else. A flag that needs a value (Codex `-m` has no
  default) can only be ticked once it has one; a custom flag the server doesn't allow is marked *not allowed on
  server*.
- Tick **--resume** (or **All sessions ›** above Recent) to pick a session from **any** server. A session from this
  server resumes in the folder it ran in. A Claude Code session from another server is copied here first and resumed
  in the same folder under this server's home (change it in the dialog); the original stays where it was. Add
  **--fork-session** to continue it under a new ID. Codex sessions can only resume on their own server.
- Only Home Assistant admins see New, Stop and Resume.

## Options (per server)

**Settings → Devices & services → Agent Sessions → Configure**:

| Option | What it does |
|---|---|
| Default tool | Claude Code or Codex CLI, when the server has both |
| Flags ticked by default | Per tool: which on/off flags start ticked in **New session** and are used for **Resume** |
| Model | Per tool: sent as `--model <value>` (Codex `-m <value>`) to every new and resumed session. Empty: not sent, the tool picks its own default |
| Effort | Per tool: always sent as `--effort <value>` (Codex `-c model_reasoning_effort=<value>`) |
| Custom flags | Per tool, one per line (e.g. `--chrome`). Start a line with `*` to tick it by default (then **Resume** uses it too). The server must allow each one too (see [Security](#security)) |
| Favorite folders | Offered in **New session** |
| Trusted folders | One per line, subfolders included. The tools won't ask "Do you trust this folder?" there. Written on the server when you save |
| Also trust any other folder I start a session in | Marks the folder of each session you start or resume as trusted (never `~` itself: that would trust everything in it; list it above if you want that), so it doesn't stop at "Trust this folder?". On by default; turn it off if that user's home holds code you haven't read |
| Recent sessions to show | How many past sessions the server reports |
| Check the server for changes every | Poll interval (seconds) |
| Ask before stopping a session | Inline confirmation on **Stop** |
| Position in the card | Server order in cards that don't set their own (lower first, then by name) |

Built-in flags: Claude Code `--dangerously-skip-permissions`, `--remote-control`, `--continue`, `--fork-session`
(with resume), `--model`, `--effort`, `--verbose`; Codex CLI `--dangerously-bypass-approvals-and-sandbox`, `--search`,
`-m`, reasoning effort (`-c model_reasoning_effort=none…xhigh`), `--no-alt-screen`. Checked against Claude Code 2.1.328
and Codex CLI 0.170 (source). `--remote-control` always goes last on the command line, because it takes an optional name.

## Entities and services

Each server has one sensor, `sensor.<server>_sessions`: the state is the number of running sessions, and the
attributes carry the running and recent sessions (not recorded in history). Services, for automations and scripts:

These services are admin-only: other Home Assistant users get *Unauthorized*.

- `agent_sessions.new_session`: `config_entry_id`, `tool` (`claude`/`codex`), `folder`, `args` (list), `name`
- `agent_sessions.resume_session`: `config_entry_id`, `tool`, `session_id`, `args`, optional `folder`, `name`, and
  `from_config_entry_id` (copy a Claude Code session from that server first)
- `agent_sessions.list_sessions`: resumable sessions on every server (returns a response; the card's picker uses it)
- `agent_sessions.stop_session`: `config_entry_id`, `session` (the `id` in the sensor's `running` list: `hc:<terminal>` or a
  screen's `pid.name`)

## How it works

Every *n* seconds Home Assistant runs `agent-sessions list` over a kept-open SSH connection. The agent reads local
state only: `hc ls`, `screen -ls`, Claude Code's `~/.claude/sessions/*.json` and transcripts in `~/.claude/projects/`, and
Codex's `~/.codex/state_*.sqlite`. **It does not contact Anthropic or OpenAI and uses none of your usage.** Headless
runs (`claude -p`, the Agent SDK) are not listed as recent sessions.

New sessions run `bash -lic '<tool> <flags>'`, so they get your normal login environment: in a Herdr terminal named
`agent-<tool>-<name>` when the server has herdr-core, else in a `screen` of that name. When the tool exits, the terminal
or screen closes.

A Herdr session that asks something (a permission, or whether to trust the folder) shows as **waiting**.

Moving a session: Home Assistant asks the source server's agent for the transcript (`export`, gzipped), passes it to
the target server's agent on stdin (`import`), which writes it to `~/.claude/projects/<folder>/<id>.jsonl`, and then
resumes it there. Transcripts up to 64 MB; running sessions can't be moved (stop them first).

## Security

Short version (details, what remains and recommendations in [SECURITY.md](SECURITY.md)):

- **Home Assistant's key can only run the agent**: `command=` forces it, `restrict` disables shells and forwarding,
  and `from=` accepts the key only from Home Assistant's address.
- **The server decides what is allowed, not Home Assistant.** The agent accepts nine verbs and only the built-in flags
  (model and effort values are checked). A prompt, `--settings`, `--mcp-config` or a Codex `-c` override could run
  commands, so they are refused. To allow more, list exact arguments in `~/.config/agent-sessions/allowed-args` on the
  server, one `<tool> <arguments>` per line (e.g. `claude --chrome`, or `codex --add-dir ~/shared`, which allows
  those two only together).
- **Folders must be inside the user's home**, and **Stop only closes sessions the card lists**.
- **Only Home Assistant admins** can call the services, and **the server's host key is pinned** at setup.
- **The private key is stored unencrypted** in Home Assistant's `.storage`, so use encrypted backups.
- Sessions started with the bypass flags can run any command as that user. Consider a dedicated, unprivileged user.
- Passwords are not supported on purpose.

Found a problem? Report it privately; see [SECURITY.md](SECURITY.md).

## Update

Update the integration in HACS and restart Home Assistant. When a release needs a newer agent on the servers (0.3.0
does), **Settings → Repairs** shows the install command for each server; run it there as before. It replaces the agent
and keeps the same key; running sessions keep running (they live in Herdr or `screen`, not in the agent). Until then the card says the agent is out of date, and the new features don't work on that
server.

## Remove a server

Delete the entry in Home Assistant, then on the server remove the `home-assistant-agent-sessions` line from
`~/.ssh/authorized_keys` and `rm ~/.local/bin/agent-sessions`.

## Limitations

- Codex CLI status (working/idle) and titles come from Codex's internal SQLite database. If a Codex update changes
  it, Codex sessions still start and stop but may show without a title or status.
- **▶ Resume** uses the server's default flags; pick different flags with **New session** + **--resume**.
- Only Claude Code sessions move between servers. Codex keeps its sessions in its own databases.

## Development

```bash
uv venv .venv --python 3.14 && uv pip install -p .venv -r requirements_test.txt
.venv/bin/pytest -q && .venv/bin/ruff check custom_components tests
```

The card's logic is tested by running the real card under Node (bundled by the test requirements). See
[CONTRIBUTING.md](CONTRIBUTING.md), including what to update when the agent or the installer changes.

`AGENT_SESSIONS_URL=file:///path/to/agent/agent-sessions bash agent/install.sh …` installs a local agent copy.

## License

MIT
