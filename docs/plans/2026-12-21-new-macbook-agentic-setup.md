# New Mac agentic setup

Status: active plan. The target Mac will be connected to the session before
any desktop action. This checkout is the reusable `dotfiles` side of the plan.

## Goal

Reach a useful agentic workstation with the smallest reliable bootstrap. The
setup should be repeatable, resumable, and explicit about the few steps that
must stay with the user because macOS or an account provider owns them.

## Two-Mac architecture decision

The home Mac and office Mac should each remain independently usable. They share
source repositories and declarative setup through Git. They keep credentials,
sessions, application state and managed worktrees on the machine that owns
them.

### Recommended layers

| Layer | Recommended tool | What it provides |
| --- | --- | --- |
| T3 remote agent control | T3 LAN pairing over Tailscale, with T3 Connect optional | Remote T3 hosts, threads and delegation without making the cloud account the transport |
| Private network | Tailscale | Stable device names, encrypted reachability, SSH, and access control between the two Macs |
| Agent-native GUI control | Cua Driver, with Cua Spaces when useful | Accessibility-tree actions, desktop streaming, app control and isolated Spaces |
| Human emergency administration | Apple Remote Desktop or macOS Screen Sharing over Tailscale | Full-screen observation and manual administration when an agent path is unavailable |

T3 LAN pairing over Tailscale is the primary control plane for this user's
two-Mac workflow. T3's desktop host can enable network access and create a
one-time pairing link, or a headless host can run `t3 up --lan` and `t3 pair`.
T3 Connect remains an optional account-backed relay when access from outside
the tailnet is useful. Tailscale supplies the private transport for SSH, Git
and services. Cua is an optional GUI and isolated-agent layer. Apple Remote
Desktop is an administrative viewer and command tool for recovery.

T3's remote-access documentation covers [T3 Connect, linked environments and
SSH environments](https://github.com/pingdotgg/t3code/blob/main/docs/user/remote-access.md).

### T3 Code and Cua Spaces

The Cua Spaces screen in the screenshot is Cua's own agent workspace. It is a
chat and orchestration surface that can assign work to supported agents and
computers. It is separate from T3 Code's thread UI.

Current Cua documentation describes direct connections for Codex, Claude Code
and other supported agents. T3 Code is not a first-class Cua Spaces client in
the setup we have verified. T3 Code can still use Cua Driver where its MCP
server is configured, and Cua Spaces can still provide a remote desktop or an
isolated Space. A local orchestrator can own the parent thread while a remote
T3 host runs a delegated child. The child agent uses that host's local
provider homes and Cua Driver. The two runs share thread context through T3's
delegation and project state, while credentials and desktop permissions stay
on their owning Mac.

You do not need to use the computer only through agents. T3 manages threads and
environments. Cua Driver or macOS Screen Sharing manages the full desktop.
Ordinary local use remains available on either Mac.

### What Cua Spaces gives us

- An account-level list of both Macs with device approval, audit history and
  revocation.
- An outbound relay, so pairing works across home and office networks without
  router port forwarding.
- A shared desktop that an agent can observe and control through Cua Driver's
  window, accessibility, screenshot, keyboard and pointer tools.
- Isolated Spaces that can run agents, commands and services on a selected Mac,
  with lifecycle controls and optional host-network access.
- A way to connect supported coding agents on each Mac while keeping their
  sign-ins and local application state on that Mac.

Cua Spaces does not manage power state, replace private-network access for
arbitrary services, or synchronize T3 Code's sessions and provider settings.
Those responsibilities stay with macOS power settings, Tailscale, Git and the
native T3 installation on each computer. T3 LAN pairing also needs the host
server or background service to stay running when the desktop app's last
window is closed.

### Always-online requirements

Remote reachability has two levels. Shell and service reachability needs a
powered Mac, a working network and Tailscale. Desktop reachability also needs a
logged-in graphical session, the Cua host helper, and macOS Accessibility and
Screen Recording grants.

For the office Mac, use continuous power, a stable network connection, wake or
sleep settings that match the intended availability, and Cua's launch-at-login
helper. For the laptop, true 24-hour desktop reachability requires power and a
session that stays awake. A sleeping or closed laptop may remain visible in
Tailscale while its desktop is unavailable. Auto-login trades security for
post-reboot convenience and should be an explicit decision.

### Management paths

| Task | Primary path |
| --- | --- |
| Run a shell command on the other Mac | SSH over Tailscale |
| Work in a repository on the other Mac | T3 LAN pairing, an SSH environment or optional T3 Connect |
| Drive System Settings, installers and signed-in apps | Cua Driver or macOS Screen Sharing |
| Run an isolated build or agent | A Cua Space when isolation is useful, otherwise a T3 thread |
| Recover a broken agent connection | Apple Screen Sharing or ARD over Tailscale |

### Rollout order

1. Install T3 Code on both Macs. Enable T3 network access on each host and
   create a one-time LAN pairing link.
2. Install and sign in to Tailscale on both Macs. Give them durable names such
   as `home-mac` and `office-mac`, then verify SSH and the tailnet ACLs.
3. Add the remote T3 environment from the other Mac over the Tailscale name.
4. Bootstrap `dotfiles` and `agent-kit` independently on both Macs.
5. Add Cua Driver or Cua Spaces only for GUI automation, desktop streaming or
   isolated Spaces. Keep Cua desktop sharing off until it is needed.
6. Run the two-machine smoke matrix. Check T3 LAN pairing, delegated threads, SSH,
   a harmless remote command, and full-desktop recovery.

## Ownership

| Area | Owner | Result |
| --- | --- | --- |
| Shell, Git, mise, runtimes, Homebrew and App Store inventory | `dotfiles` | Declarative machine bootstrap |
| Provider launchers | `dotfiles` | Native Claude, npm-owned Codex, and cua-driver |
| Instructions, skills, shared defaults, hooks and links | `agent-kit` | Portable agent layer |
| Tailscale, SSH keys, GPG key and OAuth grants | User and native secret stores | No secrets in Git or chat |
| Accessibility, Screen Recording and 1Password permissions | User in System Settings | Required for desktop automation |
| Project runtimes and MCP declarations | Each project repository | Project-local behavior |

## Execution plan

## Smooth setup recipe

Keep the setup in phases. The user completes a small batch of account and
privacy gates, then an agent runs all deterministic work that those gates
unblocked. This avoids switching between a person and an agent for every
individual application.

| Checkpoint | User does once | Agent does immediately after |
| --- | --- | --- |
| A. Desktop ready | Create the macOS account, connect Wi-Fi, and sign in to T3 Connect | Confirm identity, OS, architecture and T3 host reachability |
| B. Computer reachable | Approve T3 Connect. Grant Cua permissions only when GUI automation is needed | Start a visible desktop session or a remote T3 task |
| C. Accounts available | Sign in to App Store, 1Password, GitHub, Tailscale and the chosen agent providers | Install packages, restore non-secret files, and verify each account without printing secrets |
| D. Agent layer | Approve the one-time root-owned settings links if desired | Install `agent-kit`, skills, shared defaults, hooks and provider wiring |
| E. App finishing | Complete passkeys, OAuth, browser import and any payment prompts | Run the final smoke tests and report only remaining failures |

Run the secret-free preflight at every resume point:

```sh
cd ~/code/github.com/carljohan/dotfiles
mise run new-machine:preflight
```

It prints which commands and account integrations are available without
printing credentials. A failed check is a checkpoint, not a reason to restart
the setup from scratch.

### 0. Connect and identify the target

1. Connect the new Mac to the session.
2. Record `hostname`, macOS version, architecture, current user, and the
   frontmost app.
3. Check that the target is the intended machine before opening apps or
   writing files.
4. Inventory existing work, accounts and installed tools. Do not copy
   application homes, sessions, caches, managed worktrees or credential files.

### 1. Bootstrap the machine spine in a terminal

This phase is intentionally terminal-first. It is easier to audit and rerun
than typing a long shell bootstrap through a GUI.

```sh
curl -fsSL https://mise.run | sh
git clone https://github.com/carljohan/dotfiles.git \
  ~/code/github.com/carljohan/dotfiles
cd ~/code/github.com/carljohan/dotfiles
~/.local/bin/mise trust
~/.local/bin/mise bootstrap plan
~/.local/bin/mise bootstrap --locked
~/.local/bin/mise bootstrap status
~/.local/bin/mise doctor
```

Before this phase, sign in to the App Store if the machine should receive the
declared App Store application. The bootstrap is idempotent and can be rerun
after a failed package, permission or sign-in step.

### 2. Install the agent layer

Clone the private repository at its durable path and install from that clone,
not from an application-managed or temporary worktree.

```sh
git clone <private-agent-kit-url> ~/code/github.com/carljohan/agent-kit
cd ~/code/github.com/carljohan/agent-kit
mise trust
mise run install
mise run check
mise run agent
```

Apply the one-time root-owned system links printed by `mise run check`, or use
the documented no-root T3 provider arguments. Run `mise run status` after the
links are in place.

### 3. Hand off to a local agent

Once `agent-kit` is installed, start a fresh trusted task on the new Mac and
give it this bounded job:

> Read `dotfiles/README.md`, `agent-kit/AGENTS.md`, and the new-machine
> checklist. Run the read-only status checks first. Complete only idempotent
> bootstrap and link-install steps. Stop at authentication, privacy prompts,
> payment, or secret restoration and report the exact window and next action.

The local agent can finish deterministic work and leave a short checkpoint for
the next task. It should not receive copied harness state or credentials.

### 4. Complete user-owned gates

Use visible watch-mode desktop automation for ordinary UI work after the user
has granted T3 Code Accessibility and Screen Recording. The user must handle
macOS permission prompts, Touch ID, passkeys, payment and browser login gates.

Cluster the gates into one short account session. Complete them in this order:

1. Accessibility and Screen Recording for T3 Code.
2. 1Password CLI integration and Files & Folders access for the host app.
3. Tailscale sign-in and SSH key restoration from 1Password.
4. GitHub and provider sign-ins.
5. Ardia import and its Command Line plugin.
6. GPG key restoration and signing check.

The expected handoff after each gate is explicit:

| Gate | User action | Agent follow-up |
| --- | --- | --- |
| 1Password | Sign in, enable CLI integration, and grant Files & Folders access to the host app | Run `op whoami` without showing its output, then restore named SSH and GPG documents through `op document get` |
| Tailscale | Sign in to the Tailscale app | Run `tailscale status` and verify the Bifrost name resolves |
| GitHub | Complete `gh auth login` in a real terminal | Run `gh auth status` and configure no token files in Git |
| Providers | Complete Claude, Codex, T3 or proxy sign-ins in their native UI | Run the ownership and version checks, then a harmless fresh request |
| Browser | Import the browser profile and finish passkeys or OAuth | Run `ardia tabs` and verify the intended profile is present |
| MCP | Approve each requested browser OAuth flow | Start a fresh project task and verify only declared servers are connected |

Never paste credentials into the agent conversation. The agent should stop at
each gate, state the exact app or window waiting, and resume after the user
completes it.

The `mac-computer-use` skill describes the visible cua-driver and Ardia
workflow. It keeps the user's mouse and keyboard available and closes windows
opened by the agent when the task ends.

### 5. Verify the useful paths

At minimum, verify:

```sh
mise run claude:status
mise run codex:status
mise run providers:update
cd ~/code/github.com/carljohan/agent-kit && mise run status && mise run agent
git config user.name
gh auth status
node -v
pnpm -v
claude --version
codex --version
```

On a Brickanta machine, also verify `ssh bifrost true`, the tunnel health
endpoint, and one fresh Codex and Claude request through each intended route.

## Remote desktop boundary

The full setup cannot be completed through remote desktop alone. Terminal
commands are the reliable path for package installation, cloning, symlinks and
verification. Desktop automation is the right path for System Settings, app
preferences and browser flows. macOS TCC, Touch ID, passkeys, payment and
account recovery remain user-owned gates.

The first remote action on a newly connected Mac is a read-only identity and
permission check. Do not start a GUI session when cua-driver reports no host
Accessibility or Screen Recording grant.

## Connecting a vanilla Mac

The new Mac needs one short local setup before any remote tool can reach it.
Complete Setup Assistant, create the user account, connect Wi-Fi, and leave the
user signed in. macOS does not allow an external agent to grant its own
Accessibility, Screen Recording, login or account permissions.

### Preferred path: T3 LAN pairing over Tailscale

For a T3-centric two-Mac setup without a T3 account, install and sign in to
Tailscale on both Macs. In T3 Code, open **Settings → Sharing & access**, enable
**Network access**, and create a one-time pairing link. Pair from the other Mac
over its Tailscale name. A headless host can use `t3 up --lan` and `t3 pair`
instead. Keep the T3 background service enabled so closing the last app window
does not stop the host.

The paired T3 environment is the right path for managing T3 threads, projects,
remote browser tabs and environment placement. It does not expose the entire
macOS desktop. T3 Connect can be added later for access outside the tailnet.

### Optional path: Cua Spaces

1. From the existing Mac, open Cua Spaces or its web account and choose
   **Computers > Add a computer**.
2. Generate the one-time link or install command and use it on the new Mac.
   The link expires and should be created only for this setup.
3. Install Cua Spaces on the new Mac and approve the pairing on the existing
   Mac. Cua's host setup uses an outbound relay, so no inbound router port is
   required.
4. On the new Mac, grant Screen Recording and Accessibility to Cua Spaces and
   Cua Driver in System Settings. These grants cannot be completed by an agent.
5. Enable desktop control for the paired computer when a GUI task needs it.
   Cua can then inspect the visible desktop, open Terminal, and run the
   terminal-first bootstrap.

Cua Driver runs on the computer whose desktop it controls. Cua Spaces supplies
the connection and host service needed to reach another Mac. Use a fresh
one-time pairing link and revoke the computer when the setup is complete if
ongoing Cua access is not desired.

### Fallback: Apple Remote Desktop

Apple Remote Desktop is useful when Remote Management is already enabled on
the new Mac, the target user exists, and the target is reachable on the same
network or through an approved VPN. It can copy files, run commands and show a
desktop. It does not create an agent endpoint by itself. The current agent
would see an ARD viewer window rather than the target Mac's accessibility tree,
which makes GUI automation and verification more brittle.

Use ARD as a bootstrap bridge when it is already provisioned by policy. For a
fully vanilla personal Mac, T3 Connect is the simpler connection for T3 work.
Cua Spaces is now installed on the current Mac in client mode and remains
available for GUI automation after its account sign-in.

## Friction observed on 2026-12-21

- Cursor is intentionally excluded from the new Mac bootstrap. Git now uses
  the system `vi` editor and the shell no longer defines Cursor-specific
  aliases.
- `mise doctor` reports both shims and shell activation on the existing Mac.
  This is intentional for the current design because non-interactive SSH and
  background tools need shims while interactive shells use activation. Keep it
  visible and revisit it if mise gains a cleaner split.
- Running `agent-kit` checks from an application worktree reports every link
  as drifted because managed links intentionally point at the durable clone.
  Run installation and health checks from
  `~/code/github.com/carljohan/agent-kit`.
- The current cua-driver daemon has no host responsibility chain and reports
  Accessibility and Screen Recording as false. Restart it from the connected
  host app after the user grants TCC permissions.
- Cua Spaces' client-mode installer initially left a local host registration
  present even with host sharing disabled. Remove that registration when the
  current Mac is only a controller. Check `cua host status` before pairing a
  target Mac.
- While Cua Spaces is open, removing the host can be recreated by its app
  helper. For a controller-only Mac, set both shares off explicitly with
  `cua host config --desktop off --provide-spaces off` and verify the status.
- App Store packages, 1Password integration, OAuth and passkeys cannot be
  made reliable by a non-interactive shell. The plan stops at those gates and
  records the exact next action instead of retrying blindly.
- On the new Mac, Apple's Command Line Tools installer had to run as a GUI
  download before `mise` could use the developer toolchain. The download took
  roughly two minutes after an initially inaccurate estimate.
- `mise bootstrap --locked` prepared many Homebrew downloads, then stopped at
  the first Homebrew installation because `/opt/homebrew` needs one
  administrator authorization. A retry with `--skip packages --force-dotfiles`
  completed the runtimes, shell links, provider CLIs and cua-driver without
  root. The Cua installer had already left a small `~/.zshrc`, so the force
  flag was safe only after inspecting that file.
- GitHub device login worked without moving a token through chat. The remote
  Mac's existing Safari session approved the device code after the code was
  pasted locally. Keep this as the preferred headless GitHub handoff.
- A T3 Code nightly can be installed under `~/Applications` without root.
  Installing 1Password in that location is rejected by the app, and Tailscale
  still needs its administrator-installed system extension. These are separate
  gates from T3 Code's optional account sign-in.
- Cua shell commands currently warn that they use the HTTPS relay even though
  `cua mesh status` sees a direct LAN path. The current daemon did not complete
  the mesh coordinator handshake, so the warning should be recorded and the
  relay should not be treated as private transport until a direct path is
  proven.
- A long-running Codex smoke test launched through `cua do shell` was not a
  reliable unattended job boundary. The next Cua request hung and the remote
  target then stopped answering through Cua, Tailscale and T3. The cause was
  not established, so future automation should use a bounded foreground command
  or a Cua job with an explicit timeout, then verify all three heartbeats before
  starting another command.

## Office Mac checkpoint

The office Mac reached the deterministic Bifrost setup before it became
unreachable. Its existing SSH configuration reached Bifrost successfully. The
agent-kit LaunchAgent was loaded with:

```sh
launchctl bootstrap gui/$(id -u) \
  ~/Library/LaunchAgents/com.brickanta.bifrost-tunnel.plist
curl --noproxy '*' -sS -o /dev/null -w '%{http_code}\n' \
  http://127.0.0.1:8317/v1/models
```

The expected proxy response was `401`, which proves the tunnel is listening
without revealing its credential. The pinned Codex CLI and Claude Code
launchers were installed with `mise`. The remaining provider wiring and smoke
test must resume only after the office Mac answers Tailscale and T3 again.

## Automation backlog

1. Add a preflight that validates every Homebrew cask token against the
   Homebrew API before a release is merged.
2. Add a resumable `new-machine` wrapper that prints phase checkpoints and
   separates deterministic work from user-owned gates.
3. Make the agent-kit doctor identify a durable clone versus a worktree before
   reporting link drift.
4. Add a concise TCC readiness check with a human-readable System Settings
   instruction.
5. Add a fresh-machine smoke test that runs `mise bootstrap plan` against the
   platform profiles without touching the current host.
6. Add a small checkpoint file or machine-readable report so a local agent can
   resume after an account gate without repeating completed phases.

## Rollback

The Cursor exclusion, editor fallback and alias removal are reverted with Git
as one commit. The plan itself is documentation and can be removed or
superseded by a dated plan. No machine state, account, credential or
application-owned directory is part of this change.
