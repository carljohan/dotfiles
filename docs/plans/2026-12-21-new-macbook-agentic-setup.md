# New Mac agentic setup

Status: active plan. The target Mac will be connected to the session before
any desktop action. This checkout is the reusable `dotfiles` side of the plan.

## Goal

Reach a useful agentic workstation with the smallest reliable bootstrap. The
setup should be repeatable, resumable, and explicit about the few steps that
must stay with the user because macOS or an account provider owns them.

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

Complete the gates in this order:

1. Accessibility and Screen Recording for T3 Code.
2. 1Password CLI integration and Files & Folders access for the host app.
3. Tailscale sign-in and SSH key restoration from 1Password.
4. GitHub and provider sign-ins.
5. Ardia import and its Command Line plugin.
6. GPG key restoration and signing check.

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
- App Store packages, 1Password integration, OAuth and passkeys cannot be
  made reliable by a non-interactive shell. The plan stops at those gates and
  records the exact next action instead of retrying blindly.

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

## Rollback

The Cursor exclusion, editor fallback and alias removal are reverted with Git
as one commit. The plan itself is documentation and can be removed or
superseded by a dated plan. No machine state, account, credential or
application-owned directory is part of this change.
