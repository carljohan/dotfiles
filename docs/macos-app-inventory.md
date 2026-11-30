# macOS application ownership

`mise.macos.toml` is the source of truth for applications installed through
Homebrew or the Mac App Store CLI. The applications below are intentional
exceptions that must be installed or updated through their own distribution
channel.

## App Store managed outside bootstrap

- 1Password for Safari
- Keynote
- Microsoft Excel
- Numbers
- Pages

Things is also distributed through the App Store, but is declared in
`mise.macos.toml` by its App Store ID.

## Browser extensions

Install these in every browser, including new ones. Safari gets its
versions from the App Store; other browsers get theirs from their extension
stores.

- Dark Reader
- Notion Web Clipper
- uBlock Origin Lite

## Vendor managed

- calibre
- Circleback
- Claude Code CLI (`~/.local/bin/claude`, native `latest` channel)
- Codex CLI (global npm package under the pinned mise-managed Node)
- Copilot Money
- cua-driver (`~/.local/bin/cua-driver`, vendor installer; updated by `providers:update`)
- Grok Bot
- Microsoft Teams
- Obsidian
- T3 Code Nightly
- WebTorrent
- Writer

These exceptions are inventory only. The repository does not own their user
data, credentials, updater state, or application configuration.
