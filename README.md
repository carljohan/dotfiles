# dotfiles

Public, secret-free shell, Git and machine bootstrap configuration managed with
[mise](https://mise.jdx.dev). The repository supports Apple silicon macOS and
x86-64 Linux.

## Bootstrap a machine

Review the repository before trusting its mise configuration. Run these
commands as the target user's normal account.

```sh
curl -fsSL https://mise.run | sh
git clone https://github.com/carljohan/dotfiles.git "$HOME/code/github.com/carljohan/dotfiles"
cd "$HOME/code/github.com/carljohan/dotfiles"
~/.local/bin/mise trust
~/.local/bin/mise bootstrap --locked --skip packages --dry-run
```

Inspect the proposed changes, then apply the lean profile.

```sh
~/.local/bin/mise bootstrap --locked --skip packages
~/.local/bin/mise bootstrap status
~/.local/bin/mise doctor
```

The lean profile installs the pinned runtimes, shell and Git configuration,
and vendor-managed command-line tools. It skips Homebrew, App Store and other
system packages so those choices can be reviewed separately.

For the complete macOS or Linux inventory, review the package plan first.

```sh
mise bootstrap plan
mise bootstrap --locked
mise bootstrap status
```

On a human macOS workstation, load the optional desktop applications through
the `human` environment. It adds to the macOS baseline and does not include
Google Chrome.

```sh
mise -E human bootstrap --dry-run
mise -E human bootstrap
```

## Verify and troubleshoot

The setup report is read-only and safe to use from scripts.

```sh
mise run --skip-tools new-machine:preflight
mise run --skip-tools new-machine:preflight --json
```

On a MacBook that stays plugged in, [closed-lid setup](docs/macos-app-inventory.md#closed-lid-operation)
is opt-in. Run `mise run --skip-tools awake setup` from the desktop and
check `mise run --skip-tools awake status` before leaving.

## Update

Inspect local changes before updating an existing checkout.

```sh
git status --short
git pull --ff-only
mise bootstrap --locked --skip packages --dry-run
mise bootstrap --locked --skip packages
```

To refresh pinned runtime versions, review the resulting lockfile changes
before committing them.

```sh
mise lock --bump
```

## Ownership

- `mise.toml` contains shared tools and dotfile links.
- `mise.macos.toml` and `mise.linux.toml` contain platform-specific packages
  and links.
- `mise.lock` and `mise.linux.lock` pin the supported runtime downloads.
- `dotfiles/common`, `dotfiles/macos` and `dotfiles/linux` contain the shell,
  Git and prompt configuration.
- `docs/` contains the optional application inventory and Mac recovery notes.

Credentials, private keys, sign-ins, application state and project setup stay
in their native stores or in the relevant project repository. Machine-local
mise overrides belong in the ignored `mise.local.toml` files.
