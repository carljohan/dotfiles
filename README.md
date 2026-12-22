# dotfiles

Shell, Git, and machine bootstrap for my development environments. Public, secret-free, and driven entirely by [mise](https://mise.jdx.dev).

Canonical checkout: `~/code/github.com/carljohan/dotfiles`

## New machine

### Start a lean Mac

From a signed-in desktop, [establish access and protect the first SSH session](docs/plans/2026-12-21-new-macbook-agentic-setup.md#when-the-user-needs-to-be-present).
Plug in, leave the lid open and keep screen lock enabled. Check
`xcrun --version` while someone is there. If Command Line Tools are missing,
run `xcode-select --install` and finish the system prompt before cloning.

Run on the **target Mac** as its usual user. Skip installed steps. If the
checkout exists, verify its origin and local changes before using it.
Review the checkout before trusting its mise configuration.

```sh
curl -fsSL https://mise.run | sh
git clone https://github.com/carljohan/dotfiles.git ~/code/github.com/carljohan/dotfiles
cd ~/code/github.com/carljohan/dotfiles
~/.local/bin/mise trust
~/.local/bin/mise bootstrap --locked --skip packages --dry-run
```

Check the proposed links. If a file conflicts, inspect and preserve the
existing settings before proceeding. Once the preview succeeds, run from
the same checkout.

```sh
~/.local/bin/mise run --skip-tools new-machine:bootstrap
~/.local/bin/mise run --skip-tools new-machine:preflight
```

This installs the locked runtimes and missing provider launchers, skips
Homebrew and App Store packages, and holds off idle sleep during bootstrap.
A separate [two-hour hold](docs/plans/2026-12-21-new-macbook-agentic-setup.md#power-during-setup)
survives SSH disconnects. Check it from a new connection.

```sh
cd ~/code/github.com/carljohan/dotfiles
mise run --skip-tools awake status
mise run codex:status
mise run claude:status
```

For scripts, use `mise run --skip-tools new-machine:preflight --json`.
This prints versioned [machine observations](docs/plans/2026-12-21-new-macbook-agentic-setup.md#install-the-minimum)
without account output. After agent-kit is installed, use
`agent doctor --setup` from the target shell for a combined report.

Continue with [the remaining installers and approvals](docs/plans/2026-12-21-new-macbook-agentic-setup.md#prepare-the-administrator-and-account-prompts).
For agent setup, follow `docs/new-mac.md` in the private `carljohan/agent-kit`
checkout on the controlling machine. For an unattended Mac, include
[restart recovery](docs/plans/2026-12-21-new-macbook-agentic-setup.md#verify-access-after-restart).

### Full inventory

For a personal Mac with App Store access or a Linux machine, install mise,
clone and trust the checkout as above. Review the full package list before
applying it. The macOS inventory includes personal applications.

```sh
~/.local/bin/mise bootstrap plan
~/.local/bin/mise bootstrap --locked
~/.local/bin/mise bootstrap status
~/.local/bin/mise doctor
```

## Existing machine

Check `git status --short` before `git pull --ff-only`. Review changes to
the configuration before running `mise trust`. For a lean Mac use
`mise bootstrap --locked --skip packages`. For the full inventory use the
[full sequence](#full-inventory). Open a fresh shell and verify the launchers.

## Bump tool versions

```sh
mise lock --bump
```

Review the lockfile changes, bootstrap both machines, then push.

## How it works

- `mise.toml` holds shared tools and dotfile symlinks. `mise.macos.toml` and `mise.linux.toml` are selected automatically per platform; the macOS profile also declares Homebrew formulae and casks.
- Lockfiles pin exact versions of mise-owned tools for the two supported targets: `macos-arm64` (laptop) and `linux-x64` (Bifrost).
- Claude Code is installed natively on each host on the `latest` channel. Anthropic owns its background updates; the repository records the installation policy but does not pin the binary version.
- Codex is installed globally under the pinned mise-managed Node. npm owns the package version so T3 Code's npm update action updates the selected binary; rerunning bootstrap recreates it after a Node version change.
- Both provider CLIs track their latest release. `mise run providers:update` updates Codex through npm and Claude Code through its native updater, updates cua-driver on macOS without its agent wiring when its sessions are idle, and stops its idle daemon if the version changed, then runs both status checks; run it on each host, including Bifrost, when a release lands. Restart T3 afterwards so new sessions use the new Codex.
- `dotfiles/` contains the actual configs: `common/` (gitconfig, global gitignore, starship), `macos/` (zsh, Git platform settings), `linux/` (bash, Git platform settings).
- The prompt is Starship, initialized from each shell's native startup file.
- Interactive shells use mise activation, while non-interactive shells keep mise shims on `PATH` so SSH commands and background tools resolve the same pinned runtimes.
- Apps deliberately managed outside bootstrap are listed in [`docs/macos-app-inventory.md`](docs/macos-app-inventory.md).

## Not in this repo

- Credentials and private keys. The macOS bootstrap installs `gpg` and `pinentry-mac`, but the Git signing key is restored from 1Password by the agent-kit new-machine checklist.
- Sign-ins. The user approves Tailscale during initial access and completes the remaining required logins in the native apps.
- Agent state and personal Agent Skills/MCP config — those live in the private `carljohan/agent-kit` repository.
- Project-specific setup — that belongs in each project's own repo.
