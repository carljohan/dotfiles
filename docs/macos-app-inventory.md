# macOS application ownership

`mise.macos.toml` and `mise.human.toml` are the source of truth for
applications installed through Homebrew or the Mac App Store CLI. The human
profile is loaded with `mise -E human` and adds desktop applications to the
macOS baseline.

## Closed-lid operation

For unattended use on AC without an external display, run this as
the signed-in administrator, without `sudo`. Keep the lid open on a hard,
ventilated surface. The [temporary idle hold](plans/2026-12-21-new-macbook-agentic-setup.md#power-during-setup)
alone cannot prevent lid sleep.

```sh
mise run --skip-tools awake setup
mise run --skip-tools awake status
```

If the App Store opens, install [Amphetamine](https://apps.apple.com/app/id937984704)
and rerun setup. The task opens the app and stages the verified helper
when needed. Finish the native prompts and configure the rule below.
Ordinary bootstrap leaves sleep settings unchanged.

### Power Protect on Apple silicon

Amphetamine's ordinary idle sleep protection still allows lid sleep.
Closed-Display Mode can fail when external power changes. [Power Protect
for Amphetamine 5.x](https://x74353.github.io/Amphetamine-Power-Protect/)
addresses that case. Use the [version guide](https://github.com/x74353/Amphetamine#powerprotect-for-amphetamine-6-)
before choosing a package. The 5.x helper lets any local administrator
toggle system sleep for **all power sources** without reauthenticating.
Keep this an explicit choice for a stationary Mac.

1. For Amphetamine 5.3.2, setup checks the disk image digest, installer
   signature and Gatekeeper assessment. Approve Power Protect in Apple
   Installer, then close Installer. Setup checks the 1.0 receipt and the
   current user's script digest. Review new versions before changing the pin.
2. In Amphetamine Settings, enable **Launch Amphetamine at login**.
   Leave automatic sessions at launch and wake off. Enable **Triggers**.
   Bluetooth access is optional for an AC rule.
3. Add or edit a trigger with only the connected power adapter criterion. Allow
   display sleep and the screen saver. Clear **Allow system to sleep when
   display is closed** for that trigger. Restart an existing closed-display
   session after installing the helper.
4. In Amphetamine → Settings → System Control, enable **Allow display sleep
   when screen is locked**. For automatic locking also select
   **Lock screen immediately after display is closed**. This applies
   to active closed-display sessions. Amphetamine needs Accessibility,
   which grants broader control of the Mac. If approved in System Settings
   → Privacy & Security → Accessibility, return and check the box again.
5. Start a fresh session after changing the lock setting. An existing
   session can keep the Mac awake without locking it. With the lid open,
   unplug for ten seconds and confirm the trigger releases and
   `SleepDisabled 1` clears. Reconnect, wait five seconds and check that
   both return. Leave the charger connected for everyday use.
   Verify the lock with the [lid test](plans/2026-12-21-new-macbook-agentic-setup.md#power-during-setup)
   before relying on it. Otherwise lock manually with **Control–Command–Q**.
6. Test a fresh SSH connection, T3 and Screen Sharing from a second
   network, such as a phone hotspot on the controller. Check the actual
   services even when Tailscale ping succeeds.
7. To test restart recovery, first finish active tasks, save work and
   arrange local FileVault unlock. Keep the lid open and the charger
   connected. Verify a new boot time, then check Tailscale, SSH, T3,
   tunnels and the AC trigger before launching any of them by hand.
   Run `mise run --skip-tools awake status` after login. An active
   Amphetamine trigger can coexist with `SleepDisabled 0`. Keep the lid
   open in that case. Unplug for ten seconds, reconnect and check for
   both the trigger and `SleepDisabled 1` in `pmset -g` before testing
   lid closure. If protection still fails, leave the lid open on AC.

Other apps can still prevent sleep. Check before putting the Mac in a bag.

To undo, open the lid, disable the AC trigger and end its session.
Disable launch at login and revoke Amphetamine's Accessibility access if
unused. Follow the vendor's removal guide if you also want to remove the
helper.

### If the screen stays on

Locking and display sleep are separate. Check `pmset -g assertions` for
`PreventUserIdleDisplaySleep`. If an app needs to stay running, a MacBook
with Command Line Tools can opt into a display-only sleep request.

```sh
mise run --skip-tools display-sleep install
mise run --skip-tools awake status
```

The per-user LaunchAgent listens for lid closure. Two seconds later it runs
`pmset displaysleepnow` once if the Mac is still closed on AC and only the
built-in display is online and awake. It skips external or virtual monitors
and leaves system sleep, locking and remote access to their existing owners.
An app that requests a new screen capture can wake the display again.

Check `mise run --skip-tools awake status` over SSH for
`Built-in display: asleep`. Check the lock and remote connection separately.
To test locally, leave the lid closed for at least ten seconds. After
reopening, check the one-time result in the macOS log.

```sh
/usr/bin/log show --last 10m --style compact --predicate 'process == "com.carljohan.dotfiles.display-sleep" AND eventMessage CONTAINS "Lid closed"'
```

Rerun the install command after changes to the helper. Remove it with
`mise run --skip-tools display-sleep remove`.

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
