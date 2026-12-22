# Set up a second Mac for agent work

Status as of 2026-12-22 — tested on an Apple silicon Mac from an existing
desktop login. The private agent-kit guide covers provider credentials and
connections to work services. This guide covers the machine.

## Get one reliable connection first

1. Plug the Mac in, connect Wi-Fi and keep the lid open. In Battery → Options,
   prevent automatic sleep on power adapter when the display is off. Leave
   screen lock enabled. After a restart, FileVault and the user login may
   need a person before login agents can run.
2. Install Tailscale and sign in on both Macs. In System Settings → General →
   Sharing, allow Remote Login only for the target user and enable Screen
   Sharing for the intended users. Restrict access to trusted devices.
   Screen Sharing is the manual recovery path. Test it with Finder → Go →
   Connect to Server and `vnc://<tailnet-name>`.
3. Verify the target's SSH host key. Authorize the controller's **public**
   key on the target, scoped to the controller's tailnet address. Preserve
   existing keys. Check the target from the controller before changing it.

```sh
tailscale ping --c=1 --timeout=5s "${TARGET_HOST:?Set TARGET_HOST to the tailnet name}"
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=5 \
  "${TARGET_USER:?Set TARGET_USER to the Mac username}@$TARGET_HOST" 'hostname; id -un; sw_vers; uname -m'
```

Use SSH over Tailscale for shell work. Cua Spaces can help with initial
access or an isolated desktop. A Cua relay warning means the relay can read
the session even when mesh status shows a LAN route. Keep credentials,
pairing data and private documents out of that path. No Cua or T3 cloud
account is needed for SSH, Screen Sharing or T3 LAN pairing.

## Install the minimum

Finish Command Line Tools in the macOS UI if `xcrun --version` fails.
Follow the [README](../../README.md) to install mise, clone into the durable
directory, trust the config and inspect the plan. To defer the Homebrew and
App Store inventory, run the following in the checkout.

```sh
~/.local/bin/mise bootstrap --locked --skip packages
~/.local/bin/mise run new-machine:preflight
~/.local/bin/mise run codex:status
~/.local/bin/mise run claude:status
```

Inspect existing files before resolving a symlink conflict. A GUI installer
can append PATH lines to a linked file and change the checkout. Check
`git status --short` before updating.

## Add development tools in one administrator session

On Apple silicon, get `Homebrew.pkg` from the [official Homebrew
release](https://github.com/Homebrew/brew/releases/latest). Download it to
a private directory created with `mktemp -d`. Opening a package in Downloads
through desktop automation can prompt for access to the whole folder.
Match the published SHA-256 and check the package with
`pkgutil --check-signature` and `spctl --assess --type install`.

An agent with local desktop access can open the verified package in Apple
Installer and advance to **Install**. Leave administrator authorization to
the user over Screen Sharing. If opening the package times out, check for
an existing installer window and privacy prompts before trying again.
After the installer finishes, open a fresh shell as the same user. Install
just the tools for signing, search, Git's configured pager and shell checks
from the dotfiles checkout.

```sh
mise bootstrap packages apply brew:gnupg brew:pinentry-mac brew:ripgrep brew:git-delta brew:shellcheck
mise run new-machine:preflight
```

Restore the signing key separately using the private checklist. Confirm
a signed commit in a temporary repository before relying on remote commits.

If Ardia is absent, use `mise bootstrap packages apply brew-cask:ardia`.
The signed app from the same upstream release can also be installed before
Homebrew. On first launch the agent can skip imports, leave the default
browser, Dock and login items unchanged, select **Command Line** and click
**Set up agents**. For an existing profile use Settings → Plugins → Command
Line. Check `ardia tabs >/dev/null` to verify the connection without logging
open tabs. Keep browser sign-ins on the device.

For the full app list, review `mise bootstrap plan` and rerun
`mise bootstrap --locked` in a real terminal with the operator available
for administrator and App Store prompts. Check for apps already installed
outside Homebrew before applying casks. Cursor is excluded.

Install 1Password in `/Applications`, enable CLI integration and approve
privacy prompts on the Mac. Keep the signed CLI in a durable location.
Links into a package manager's staging cache can break on cleanup.
Complete GitHub device login in the user's
terminal. Check private repository access from the actual T3 session before
repeating a login. A non-interactive SSH session can lack Keychain access.

## Hand off to T3

- Install T3 Code, enable the background service and use Tailscale Serve
  for the host's loopback listener. Verify the URL is tailnet-only. Keep
  public forwarding off. A user-local app in `~/Applications` works.
- Check `t3 --version` in the shell that will run tasks. If only
  `~/.t3/bin/t3` works and the destination is unused, expose that launcher
  with `ln -s "$HOME/.t3/bin/t3" "$HOME/.local/bin/t3"`.
- Pair over the Tailscale URL in Sharing & access. Agent links are
  directional. Pair the reverse direction if the second Mac should manage
  the first. Check `t3 environment list` and renewal dates on both machines.
  Use the environment's own projects and provider homes.
- Install agent-kit from its durable private clone. Set provider PATHs
  explicitly, including `~/.local/bin` and the mise shims as absolute paths.
  Use the private setup guide to test each provider in a fresh child.
- Ask that child to report hostname, working directory, Node and pnpm
  versions and success of a private Git read. Check the return link too.
  Verify local desktop grants separately with `cua-driver call
  check_permissions '{}'` from the target host before UI work.

## Resume after a disconnect

Test Tailscale, SSH and T3 separately. If all disappear, check power, lid,
network and `pmset -g log`. A reachable host and a sleeping display can
coexist. A sleeping Mac may be unreachable despite its saved pairing.

Run `mise run new-machine:preflight` from the durable checkout and compare
with a plain SSH command such as `command -v node && codex --version`.
SSH commands use `.zshenv` for user tools, mise shims and Homebrew when
installed. A host shell using `/bin/sh` skips the zsh files.
Use an explicit PATH or `mise exec` there. A launcher on disk alone failed
to start when Node was missing from PATH.

Use a bounded foreground command or a proper job with an exit status. Check
the previous result before retrying. Keep authentication, macOS permission
prompts, browser imports, passkeys and signing in their native interfaces.
