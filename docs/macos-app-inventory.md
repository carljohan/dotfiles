# macOS application ownership

`mise.macos.toml` is the source of truth for applications installed through
Homebrew or the Mac App Store CLI. The applications below are intentional
exceptions that must be installed or updated through their own distribution
channel.

## Browser extensions

Install these in every browser, including new ones. Safari gets its
versions from the App Store; other browsers get theirs from their extension
stores.

- 1Password
- Dark Reader
- Notion Web Clipper
- uBlock Origin Lite

## Raycast extensions

Raycast settings stay in the app; install these from the Raycast Store.

- 1Password

## Vendor managed

- Claude Code CLI (`~/.local/bin/claude`, native `latest` channel)
- Codex CLI (global npm package under the pinned mise-managed Node)
- cua-driver (`~/.local/bin/cua-driver`, vendor installer; updated by `providers:update`)
- Grok Bot
- T3 Code Nightly

These exceptions are inventory only. The repository does not own their user
data, credentials, updater state, or application configuration.
