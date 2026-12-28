# macOS application ownership

`mise.macos.toml` and `mise.human.toml` are the source of truth for
applications installed through Homebrew or the Mac App Store CLI. The human
profile is loaded with `mise -E human` and adds desktop applications to the
macOS baseline.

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

### Power Protect on Apple silicon

Amphetamine's ordinary idle sleep protection still allows lid sleep.
Closed-Display Mode can fail when external power changes. [Power Protect
for Amphetamine 5.x](https://x74353.github.io/Amphetamine-Power-Protect/)
addresses that case. Use the [version guide](https://github.com/x74353/Amphetamine#powerprotect-for-amphetamine-6-)
before choosing a package. The 5.x helper lets any local administrator
toggle system sleep for **all power sources** without reauthenticating.
Keep this an explicit choice for a stationary Mac.

1. Verify the target user and Mac. Stage the official disk image in a
   private temporary directory, verify it with `hdiutil verify` and mount
   read-only. Check the package with `pkgutil --check-signature` and
   `spctl --assess --type install`. Match the signing team to Amphetamine.
2. Use Apple Installer in the target user's desktop session. Group the
   administrator approval with the other setup prompts. For 5.x check
   `pkgutil --pkg-info com.if.pkg.AmphetaminePowerProtect` and confirm
   `~/Library/Application Scripts/com.if.Amphetamine/powerProtect.scpt`
   reached the intended account.
3. Keep a recovery path while changing sessions. Enable launch at login
   and use a trigger for a connected power adapter. Allow display sleep
   and screen lock. Clear **Allow system to sleep when display is closed**
   for that trigger. The vendor recommends restarting an existing
   closed-display session after installing the helper.
4. With the lid open, unplug and reconnect power. On battery, the
   Amphetamine trigger should release and `pmset -g` should stop showing
   `SleepDisabled 1`. On AC, verify both return. Other apps can still
   prevent sleep. Check before putting the Mac in a bag.
5. Test a fresh SSH connection, T3 and Screen Sharing from a second
   network, such as a phone hotspot on the controller. Check the actual
   services even when Tailscale ping succeeds. Follow the
   [closed-lid test](plans/2026-12-21-new-macbook-agentic-setup.md#power-during-setup)
   with someone nearby.
6. To test restart recovery, first finish active tasks, save work and
   arrange local FileVault unlock. Keep the lid open and the charger
   connected. Verify a new boot time, then check Tailscale, SSH, T3,
   tunnels and the AC trigger before launching any of them by hand.
   Run `mise run --skip-tools awake status` after login. An active
   Amphetamine trigger can coexist with `SleepDisabled 0`. Keep the lid
   open in that case. Unplug for ten seconds, reconnect and check for
   both the trigger and `SleepDisabled 1` in `pmset -g` before testing
   lid closure. If protection still fails, leave the lid open on AC.

## Browser extensions

For a lean work Mac, set up 1Password in the work browser first. Verify
the extension is enabled in the intended profile and test autofill with
the user present. Leave personal extensions for personal profiles.
Safari uses the App Store. Other browsers use their extension stores.

- 1Password
- Dark Reader
- Notion Web Clipper (personal only)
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
