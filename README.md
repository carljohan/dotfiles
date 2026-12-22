# dotfiles

Shell, Git, and machine bootstrap for my development environments. Public, secret-free, and driven entirely by [mise](https://mise.jdx.dev).

Canonical checkout: `~/code/github.com/carljohan/dotfiles`

## New machine

For a lean Mac, start with [when the user needs to be present](docs/plans/2026-12-21-new-macbook-agentic-setup.md#when-the-user-needs-to-be-present).
Connect power and leave the lid open. After cloning and trusting the
checkout as below, use `~/.local/bin/mise run --skip-tools new-machine:bootstrap`
for the first install. It skips optional packages and App Store sign-in,
protects the install from idle sleep and starts a two-hour hold across SSH
sessions. The Mac can still lock and turn off its screen.

Use `mise run awake status`, `mise run awake start` or `mise run awake stop`
to check, renew or release the hold. See [power during setup](docs/plans/2026-12-21-new-macbook-agentic-setup.md#power-during-setup)
for the first SSH connection and closed-lid operation.

For the full inventory, sign in to the App Store first and run the following.

```sh
curl -fsSL https://mise.run | sh
git clone https://github.com/carljohan/dotfiles.git ~/code/github.com/carljohan/dotfiles
cd ~/code/github.com/carljohan/dotfiles
~/.local/bin/mise trust
~/.local/bin/mise bootstrap plan
~/.local/bin/mise bootstrap --locked
```

On a fresh Mac, `git clone` can trigger the Command Line Tools installer.
After it finishes, resume at `git clone`.

Check with `mise bootstrap status` and `mise doctor`, then open a fresh shell.

Run `mise run new-machine:preflight` after each phase. It checks executable
discovery, provider startup, the T3 service, local Tailscale state, the
Serve HTTPS name, power source, lid and sleep assertions. For unattended
Macs, [test recovery after login](docs/plans/2026-12-21-new-macbook-agentic-setup.md#verify-access-after-restart).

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
- Sign-ins. The user approves Tailscale during initial access and completes the remaining required logins in the native apps.
- Agent state and personal Agent Skills/MCP config — those live in the private `carljohan/agent-kit` repository.
- Project-specific setup — that belongs in each project's own repo.
