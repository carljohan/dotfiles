# dotfiles

Shell, Git, and machine bootstrap for my development environments. Public, secret-free, and driven entirely by [mise](https://mise.jdx.dev).

Canonical checkout: `~/code/github.com/carljohan/dotfiles`

## New machine

Copy, paste, done:

```sh
curl -fsSL https://mise.run | sh
git clone https://github.com/carljohan/dotfiles.git ~/code/github.com/carljohan/dotfiles
cd ~/code/github.com/carljohan/dotfiles
~/.local/bin/mise trust
~/.local/bin/mise bootstrap plan
~/.local/bin/mise bootstrap --locked
```

On a fresh Mac, sign in to the App Store first so bootstrap can install App Store apps. The `git clone` triggers the Xcode Command Line Tools install — accept it, then rerun the commands from `git clone` onward.

Check with `mise bootstrap status` and `mise doctor`, then open a fresh shell.

For a staged setup with a local-agent handoff, remote-desktop boundaries, and
the friction found during the latest audit, see
[`docs/plans/2026-12-21-new-macbook-agentic-setup.md`](docs/plans/2026-12-21-new-macbook-agentic-setup.md).

The plan groups manual account and privacy gates into short checkpoints. After
each checkpoint, run `mise run new-machine:preflight` and let the local agent
continue with deterministic work.

Then install agent state from the private `carljohan/agent-kit` repository and follow its new-machine checklist in `docs/app-configuration.md`. It covers the one-time Codex system layer and shared Claude settings (`/etc/codex/config.toml` and a Claude managed-settings drop-in, or `codex-shared` and `--settings` without root), which gives sandboxed Codex tasks their `PATH`, Git identity, and approval defaults.

The bootstrap task installs Claude Code through Anthropic's native `latest`
channel, Codex into the pinned Node's global npm prefix, and on macOS
cua-driver through its vendor installer, each only when missing. Claude owns its native updates; T3 Code can update the npm-owned Codex
install directly without creating a second copy. Verify the selected owners
with:

```sh
mise run claude:status
mise run codex:status
```

## Existing machine

```sh
git pull --ff-only
mise trust
mise bootstrap plan
mise bootstrap --locked
```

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
- Both provider CLIs track their latest release. `mise run providers:update` updates Codex through npm and Claude Code through its native updater, updates cua-driver on macOS without its agent wiring, then runs both status checks; run it on each host, including Bifrost, when a release lands. Restart T3 afterwards so new sessions use the new Codex.
- `dotfiles/` contains the actual configs: `common/` (gitconfig, global gitignore, starship), `macos/` (zsh, Git platform settings), `linux/` (bash, Git platform settings).
- The prompt is Starship, initialized from each shell's native startup file.
- Mise shims go on `PATH` before interactive-shell setup, so SSH commands and background tools resolve the same pinned runtimes.
- Apps deliberately managed outside bootstrap are listed in [`docs/macos-app-inventory.md`](docs/macos-app-inventory.md).

## Not in this repo

- Credentials and private keys. The macOS bootstrap installs `gpg` and `pinentry-mac`, but the Git signing key is restored from 1Password by the agent-kit new-machine checklist.
- Sign-ins. Tailscale (needed to reach Bifrost), 1Password, and each app sign in by hand after bootstrap.
- Agent state and personal Agent Skills/MCP config — those live in the private `carljohan/agent-kit` repository.
- Project-specific setup — that belongs in each project's own repo.
