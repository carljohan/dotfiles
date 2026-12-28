# Set up a second Mac for agent work

Use this checklist for the machine itself, starting at a signed-in macOS
desktop. For the whole sequence, open `agent-kit/docs/new-mac.md` on the
controller. The target can start without private Git access.

## When the user needs to be present

Aim for initial access and one planned return. Each native prompt still
needs its own decision. Skip steps that already work.

| When | User | Agent |
| --- | --- | --- |
| Initial access | Log in, connect power and Wi-Fi, keep the lid open. Approve Tailscale, choose who may connect and complete Command Line Tools if needed. | Confirm the target and test SSH and Screen Sharing. Protect the first session from idle sleep. |
| While the user is away | Nothing scheduled. | Run the lean bootstrap, stage verified installers and collect the remaining blockers. |
| Planned return | Review system prompts and handle the remaining account and signing requests. | Open each window in turn, advance to authorization and check the result. |
| Before leaving a stationary Mac | Stay for any planned power and restart tests, including local disk unlock. | Verify remote access again after login, with the temporary hold released and Screen Sharing disconnected. |

If no agent can reach the desktop yet, the user starts the first connection
locally. Test Screen Sharing from the controller before relying on it for
the second visit. Complete any local-only biometric or physical security
key steps while the user is at the Mac. A restart can require a local login.

Give the user one short list of the expected prompts and where they will
appear. Start expiring logins only when the user is ready. Check the
result directly before asking for help again. If a prompt is declined,
leave that step pending and continue independent work.

## Get one reliable connection first

1. Plug the Mac in, connect Wi-Fi and keep the lid open. Leave screen lock
   enabled.
2. Set the Mac's final name before pairing. Install Tailscale and sign in
   on both Macs. Enable launch at login. In System Settings → General →
   Sharing, allow Remote Login only for the target user and enable Screen
   Sharing for the intended users. Restrict access to trusted devices.
   Screen Sharing is the manual recovery path. Test it with Finder → Go →
   Connect to Server and `vnc://<tailnet-name>`.
3. Verify the target's SSH host key. Authorize the controller's **public**
   key on the target, scoped to the controller's tailnet address. Preserve
   existing keys. Compare the result below with the name, account and
   hardware at the target. Resolve any host key mismatch before continuing.

```sh
tailscale ping --c=1 --timeout=5s "${TARGET_HOST:?Set TARGET_HOST to the tailnet name}"
ssh -o BatchMode=yes -o StrictHostKeyChecking=yes -o ConnectTimeout=5 \
  "${TARGET_USER:?Set TARGET_USER to the Mac username}@$TARGET_HOST" 'hostname; id -un; sw_vers; uname -m; sysctl -n hw.model'
```

Use SSH over Tailscale for shell work. Cua Spaces was considered during the
initial setup, but it is not part of the current baseline. A Cua relay warning
means the relay can read the session even when mesh status shows a LAN route.
Keep credentials, pairing data and private documents out of that path. No Cua
or T3 cloud account is needed for SSH, Screen Sharing or T3 LAN pairing.

Before the user leaves, start the hold below and verify `xcrun --version`
on the target. An absent Command Line Tools install needs a desktop prompt.
Address that now. Keep setup notes on the controller so the next session
can resume even if the connection drops.

## Power during setup

As soon as SSH works, the agent can run `/usr/bin/caffeinate -i -t 7200`
in a dedicated foreground session on the target while preparing Command
Line Tools, Git and mise. Keep that session connected until the launchd
hold below is active, then end the foreground command. No installer,
administrator access or App Store login is needed.

The `new-machine:bootstrap` task starts a two-hour idle sleep hold and also
protects the bootstrap command for its entire run. To start the timer before
installing mise, run `sh dotfiles/macos/awake start` from the trusted
checkout. Once mise is available, use these commands on the target.

```sh
mise run --skip-tools awake status
mise run --skip-tools awake start
mise run --skip-tools awake stop
```

`start` renews the timer. Verify the countdown from a second SSH connection.
Only the hold survives a disconnect. Check the actual command separately.
Keep the Mac plugged in, as idle sleep is also blocked on battery during the
hold. Stop it when work finishes. Expiry releases the hold and leaves the
job idle until stopped or logged out. Nothing starts at login. The task
leaves other apps' assertions and persistent power settings alone.

For ongoing remote access with the lid open, check **Battery → Options →
Prevent automatic sleeping on power adapter when the display is off**.
An AC idle sleep value of zero means this is already configured. T3 can
hold off idle sleep during work. Check availability between tasks too.

**Lid closure is separate.** A MacBook can sleep when closed even on AC.
Use power, an external display and external input devices for supported
closed-display operation. If the Mac must run closed without a monitor,
see the [optional Amphetamine setup](../macos-app-inventory.md#closed-lid-operation).

**Before disconnecting Screen Sharing**, check the target over SSH.
`mise run --skip-tools awake status` warns when Screen Sharing holds a
closed Mac awake. Before the checkout is available, use macOS tools.

```sh
pmset -g batt
ioreg -r -k AppleClamshellState -d 1 | grep AppleClamshellState
pmset -g assertions
```

A value of `Yes` for `AppleClamshellState` means the lid is closed.
Screen Sharing can hold a sleep assertion and provide a virtual display.
Disconnecting can put the Mac to sleep even with `sleep 0` on AC and
an idle sleep hold.
If closed-lid operation is untested and nobody can open the lid, keep the
connection open and arrange local recovery before testing.

With someone nearby, verify the intended power source and closed-display
session. Release only setup holds you started and disconnect Screen Sharing.
To test Amphetamine's lock on closure, close the lid from an unlocked desktop.
From a second machine, run `mise run --skip-tools new-machine:preflight`
on the target and confirm `Console lock: locked` while the lid is closed.
If the lock is unknown or fails, reopen the lid and use **Control–Command–Q**
before leaving. A driver can keep the display awake and delay idle locking.

Leave the Mac idle past the display timeout. From another machine,
start a fresh SSH command and a T3 task. Check the power log for sleep
or a network wake during the test. A successful reconnect after waking
the Mac does not prove it stayed awake.

## Install the minimum

Follow the [lean bootstrap](../../README.md#bootstrap-a-machine). For a
remote Mac, use `~/.local/bin/mise run --skip-tools new-machine:bootstrap`
for the apply step so the two-hour hold starts. The dry run uses the same
package exclusions as the install. A full `mise bootstrap plan` can fetch
metadata for optional apps even when the user has chosen to skip them.

Inspect existing files before resolving a symlink conflict. A GUI installer
can append PATH lines to a linked file and change the checkout. Check
`git status --short` before updating. If a tool added `~/.local/bin`
again, verify the managed PATH in a fresh login shell and over SSH before
removing just the duplicate lines.

On a new SSH connection, compare the preflight with the actual shell.
Run `node --version && pnpm --version && codex --version && claude --version`
outside `mise exec`. A wrapper can exist while its runtime is missing from
the SSH path. Fix that before investigating an account.

The preflight is a report. Read missing commands and launch failures even
when it exits successfully. A fresh lean install can still lack Homebrew,
signing tools, the browser CLI and T3. Stage those separately. Verify
account access and desktop permissions in the app that will use them.

Use `mise run --skip-tools new-machine:preflight --json` for automation.
Version 1 reports the platform and command states. `found` checks PATH,
`ok` means the version command ran, and `failed` means it did not.
`off_path` identifies an existing executable in a usual install directory.
Check the shell before reinstalling anything marked `missing`.
The Mac section also reports the console lock, power, T3 job and local
Tailscale state. A missing lock flag means unknown. The JSON mode needs
Python 3 and omits hostnames, usernames, command output and addresses.

## Prepare the administrator and account prompts

When needed, stage 1Password in `/Applications` and keep its signed CLI in
a durable location. Links into a staging cache can break on cleanup.
Use the Mac's native prompts for sign-in and CLI integration.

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
brew --prefix
mise bootstrap packages apply brew:gnupg brew:pinentry-mac brew:ripgrep brew:git-delta brew:shellcheck
mise run new-machine:preflight
```

If `gh` is missing, install it with `mise bootstrap packages apply brew:gh`.
Check private repository access from the intended desktop session before
starting a device login in the user's terminal. A non-interactive SSH
session can lack Keychain access. Use the private checklist for signing
while the user is available. Verify a signed commit in a temporary repository.

The GitHub CLI may append HTTPS helper entries to a symlinked
`~/.gitconfig`. On a Mac with a machine-specific helper path, keep those
entries in Git's per-user `~/.config/git/config` instead. Check for an
existing file and a custom `XDG_CONFIG_HOME` first. Preserve the empty
helper that resets the inherited list for each host. Compare effective
settings and repeat a private `git ls-remote` from the desktop session.

## Finish browser setup

The lean bootstrap skips Google Chrome. If it is missing, install it for
Playwright tests that use the `chrome` channel. Each project manages its
own Playwright dependency.

```sh
mise bootstrap packages apply brew-cask:google-chrome
test -x "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
```

If Ardia is absent, use `mise bootstrap packages apply brew-cask:ardia`.
The signed app from the same upstream release can also be installed before
Homebrew. On first launch the agent can skip imports, leave the default
browser, Dock and login items unchanged, select **Command Line** and click
**Set up agents**. For an existing profile use Settings → Plugins → Command
Line. Check `ardia tabs >/dev/null` to verify the connection without logging
open tabs. Keep browser sign-ins on the device.

Over SSH, reuse one named session with `ardia browse --session <name>`. A
new session per command can exhaust the browser's connection limit. Close
only the session you opened. For 1Password, check the intended profile
with `ardia call extensions.list --json` and use `extensions.install` with the
[official store listing](https://chromewebstore.google.com/detail/1password-password-manager/aeblfdkhhhdcdjpifhhbdiojplfjncoa).
The store opening is an intermediate step. Verify the extension is enabled
and let the user unlock it. Check website sign-ins separately from CLI
access.

Leave optional apps for later. For the full app list, review `mise bootstrap plan` and rerun
`mise bootstrap --locked` in a real terminal with the operator available
for administrator and App Store prompts. Check for apps already installed
outside Homebrew before applying casks. Cursor is excluded.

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
- For the desktop's **Run on** picker, register the same Git repositories
  on both machines. In **Settings → Environments**, “known only through a
  link” means the desktop still needs a direct connection. Open a previous
  delegated task on the target and choose **Connect to interact**. A full
  access link with permission to manage access can pair the desktop in one
  click. Verify the target under **New thread → Run on** for each project.
- Install agent-kit from its durable private clone. Set provider PATHs
  explicitly, including `~/.local/bin` and the mise shims as absolute paths.
  Use the private setup guide to test each provider in a fresh child.
- Ask that child to report hostname, working directory, Node and pnpm
  versions and success of a private Git read. Check the return link too.
  Verify local desktop grants separately with `cua-driver call
  check_permissions '{}'` from the target host before UI work.

## Check new T3 worktrees

The project checkout and a new thread's worktree have separate ignored
files and dependencies. For each project on the target, inspect the
repository's setup instructions and T3 project scripts. Keep one setup
script per project. Enable **Run on worktree create** and wait for setup
to finish when the agent needs installed tools on its first turn.

- Use `T3CODE_PROJECT_ROOT` to identify the durable clone. Verify the
  working directory belongs to it before installing anything. Keep
  automatic setup scoped to trusted, clean checkouts.
- Use separate actions for starting servers and provisioning cloud
  resources. Leave existing worktrees and user configuration alone.
- Test from a new worktree. Check Git status after installers run and
  verify the project-specific checks from the target shell. If each
  worktree runs a server, test two simultaneous setups with another
  port already occupied.
- For a browser sign-in, open the target Mac's localhost address in
  its work browser. Verify a fresh tab after authentication. A restored
  login page can be stale even while the account works in another tab.

## Verify access after restart

Arrange for someone to unlock FileVault on site. Save work and finish
active tasks first. Leave power connected and the lid open. After login,
check a fresh SSH command, T3 project listing, Screen Sharing and the AC
trigger from the controller before starting anything manually. If using
[Power Protect](../macos-app-inventory.md#power-protect-on-apple-silicon),
check the system sleep setting again after login. The trigger alone can
give a false positive.

If SSH works but T3 reports a certificate error, run the preflight on
the target. Compare the MagicDNS name in `tailscale status` with
`tailscale serve status` and the saved T3 URL. A Mac rename can leave
both pointing at an older name. If the previous name was this Mac's
and is still free, set `PREVIOUS_NAME` to its short name and run
`tailscale set --hostname="${PREVIOUS_NAME:?}"`. Verify HTTPS from the
controller with certificate checks enabled. To follow the Mac name again, use
`tailscale set --hostname=` and update Serve and the clients together.

If Tailscale launches but stays stopped, check `tailscale status` on the
target. The VPN indicator alone can be misleading. For a stationary Mac
that should connect at every login, there is an optional one-shot fallback.
Use it only with the standalone app in `/Applications`, Command Line Tools,
the durable clone and a working sign-in. From that clone, run once.

```sh
job=com.carljohan.dotfiles.tailscale-login
dest="$HOME/Library/LaunchAgents/$job.plist"
mkdir -p "$HOME/Library/LaunchAgents"
test ! -e "$dest" && test ! -L "$dest" &&
  install -m 600 dotfiles/macos/tailscale-login.plist "$dest" &&
  launchctl bootstrap "gui/$(id -u)" "$dest"
```

After 30 seconds the job checks for a stopped client with an existing
node key. It tries `tailscale up` once with the saved settings. It leaves
login prompts to the user. It never runs before disk unlock or monitors
later disconnects. Check `launchctl print "gui/$(id -u)/$job"` for exit
code zero and repeat the remote checks. To disable, boot out this job
with `launchctl bootout "gui/$(id -u)/$job"` and move its verified plist
out of LaunchAgents. Leave Tailscale's own login item in place.

## Resume after a disconnect

Test Tailscale, SSH and T3 separately. If all disappear, check power, lid
and network. After recovery, check `pmset -g log` for `Idle Sleep` versus
`Clamshell Sleep`. A sleeping display is compatible with remote work.
A sleeping Mac may be unreachable despite its saved pairing.
On the same LAN, try connecting to the Mac's known Bonjour name on an
enabled service, for example `nc -vz -G 3 '<hostname>.local' 22`. Wake for
network access may only give a short maintenance wake. Do not rely on
Tailscale alone to wake a sleeping Mac from another network.

Run `mise run --skip-tools new-machine:preflight` from the durable checkout and compare
with a plain SSH command such as `command -v node && codex --version`.
SSH commands use `.zshenv` for user tools, mise shims and Homebrew when
installed. A host shell using `/bin/sh` skips the zsh files.
Use an explicit PATH or `mise exec` there. A launcher on disk alone failed
to start when Node was missing from PATH.

Use a bounded foreground command or a proper job with an exit status. Check
the previous result before retrying. Keep authentication, macOS permission
prompts, browser imports, passkeys and signing in their native interfaces.
