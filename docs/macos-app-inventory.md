# macOS application ownership

`mise.macos.toml` is the source of truth for applications installed through
Homebrew or the Mac App Store CLI. The applications below are intentional
exceptions that must be installed or updated through their own distribution
channel.

## Closed-lid operation

Use the [built-in idle sleep hold](plans/2026-12-21-new-macbook-agentic-setup.md#power-during-setup)
for setup. For an unattended MacBook that must stay closed without an
external monitor, [Amphetamine](https://apps.apple.com/app/id937984704)
is an optional App Store install. Once Homebrew and App Store access
are ready, skip installed components and apply only the missing ones.

```sh
mise bootstrap packages apply brew:mas
mise bootstrap packages apply mas:937984704
```

Confirm closed-display mode on that Mac with the user present. The app
can require a warning acknowledgement. Its AppleScript command to start a
new session ends the existing one, including trigger sessions. Leave an
active session alone. Keep display sleep and screen lock available.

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
