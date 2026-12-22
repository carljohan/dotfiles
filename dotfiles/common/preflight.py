"""Noninteractive machine observations. Only fixed keys and states cross the JSON boundary."""

import argparse
import getpass
import json
import os
import platform
import plistlib
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

MAC = Path(__file__).resolve().parents[1] / "macos"
TOOLS = [
    "git",
    "gh",
    "mise",
    "node",
    "pnpm",
    "claude",
    "codex",
    "codex-code-mode-host",
    "t3",
    "tailscale",
    "cua-driver",
    "ardia",
    "op",
    "brew",
    "gpg",
    "pinentry-mac",
    "rg",
    "delta",
    "shellcheck",
]
LAUNCH = ("node", "pnpm", "claude", "codex")


def read(*args):
    try:
        # Keep project-specific version managers and automatic tool downloads out of probes.
        return subprocess.check_output(
            args,
            stdin=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            cwd=Path.home(),
            timeout=5,
            env=dict(
                os.environ,
                MISE_OFFLINE="1",
                MISE_NOT_FOUND_AUTO_INSTALL="0",
                COREPACK_ENABLE_NETWORK="0",
                NO_COLOR="1",
            ),
        )
    except (OSError, subprocess.SubprocessError):
        return None


def tool_state(name):
    if shutil.which(name):
        if name in LAUNCH:
            return "ok" if read(name, "--version") is not None else "failed"
        return "found"
    extra = [
        Path.home() / ".local/bin",
        Path.home() / ".local/share/mise/shims",
        Path.home() / ".t3/bin",
        Path("/opt/homebrew/bin"),
        Path("/usr/local/bin"),
    ]
    if shutil.which(name, path=os.pathsep.join(map(str, extra))):
        return "off_path"
    return "missing"


def screen_lock():
    # The lock key may be absent. Absence does not prove an unlocked session.
    raw = read("/usr/sbin/ioreg", "-a", "-n", "Root", "-d", "1")
    if raw:
        try:
            root = plistlib.loads(raw)
            if isinstance(root, list):
                root = root[0]
            for user in root.get("IOConsoleUsers", []):
                if user.get("kCGSSessionOnConsoleKey") and user.get("kCGSSessionUserIDKey") == os.getuid():
                    locked = user.get("CGSSessionScreenIsLocked")
                    if isinstance(locked, bool):
                        return "locked" if locked else "unlocked"
        except (ValueError, TypeError, IndexError, AttributeError, plistlib.InvalidFileException):
            pass
    return "unknown"


def mac_state(tools):
    job = read("/bin/launchctl", "print", f"gui/{os.getuid()}/com.t3tools.t3code.service")
    state = {
        "command_line_tools": read("/usr/bin/xcrun", "--version") is not None,
        "t3_running": bool(job and b"state = running" in job),
        "ardia_app": any(
            (base / "Ardia.app").is_dir() for base in (Path("/Applications"), Path.home() / "Applications")
        ),
        "password_app": Path("/Applications/1Password.app").is_dir(),
        "screen": screen_lock(),
        "tailnet": "unknown",
    }
    if tools["cua-driver"] == "found":
        version_raw = read("cua-driver", "--version")
        daemon_raw = read("cua-driver", "status")
        permissions_raw = read("cua-driver", "permissions", "status", "--json")
        health_raw = (
            read("cua-driver", "call", "health_report", "{}")
            if daemon_raw and b"daemon is running" in daemon_raw
            else None
        )
        version = "unknown"
        daemon_version = "unknown"
        if version_raw:
            fields = version_raw.decode(errors="replace").split()
            if len(fields) >= 2 and fields[0] == "cua-driver":
                version = fields[1]
        if health_raw:
            try:
                candidate = json.loads(health_raw)
                if isinstance(candidate, dict) and isinstance(candidate.get("driver_version"), str):
                    daemon_version = candidate["driver_version"]
            except (TypeError, ValueError, UnicodeDecodeError):
                pass
        permissions = {}
        if permissions_raw:
            try:
                candidate = json.loads(permissions_raw)
                if isinstance(candidate, dict):
                    permissions = {
                        name: candidate[name]
                        for name in ("accessibility", "screen_recording")
                        if isinstance(candidate.get(name), bool)
                    }
            except (TypeError, ValueError, UnicodeDecodeError):
                pass
        state["cua_driver"] = {
            "version": version,
            "daemon_version": daemon_version,
            "daemon": "running" if daemon_raw and b"daemon is running" in daemon_raw else "stopped",
            "accessibility": permissions.get("accessibility", "unknown"),
            "screen_recording": permissions.get("screen_recording", "unknown"),
        }
    if tools["tailscale"] == "found":
        try:
            ts = runpy.run_path(str(MAC / "tailnet.py"))
            state["tailnet"] = ts["observe"]("tailscale", ts["query"]("tailscale", "status", "--peers=false"))
        except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
            pass
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    tools = {name: tool_state(name) for name in TOOLS}
    data = {"version": 1, "platform": sys.platform, "tools": tools}
    if sys.platform == "darwin":
        mac = data["mac"] = mac_state(tools)
        if args.json:
            raw = read("/bin/sh", str(MAC / "awake"), "status", "--facts")
            mac["power"] = dict(line.split() for line in (raw or b"").decode().splitlines())
    if args.json:
        print(json.dumps(data))
        return
    print(f"machine: {platform.node()} ({platform.system()}/{platform.machine()})")
    print(f"user: {getpass.getuser()}")
    print(
        "command-line-tools:",
        "not-applicable" if "mac" not in data else "ready" if mac["command_line_tools"] else "attention",
    )
    for name, value in tools.items():
        discovery = {"missing": "missing", "off_path": "missing (found outside PATH)"}
        print(f"command {name:20} {discovery.get(value, 'found')}")
    for name in LAUNCH:
        print(f"launch {name:21}", "ok" if tools[name] == "ok" else "failed (check PATH and bootstrap)")
    if "mac" in data:
        if tools["ardia"] != "found" and mac["ardia_app"]:
            print("Ardia app installed. Check Settings > Plugins > Command Line and PATH.")
        if "cua_driver" in mac:
            driver = mac["cua_driver"]
            grants = "accessibility={}, screen_recording={}".format(
                driver["accessibility"], driver["screen_recording"]
            )
            daemon_version = driver["daemon_version"]
            loaded = f", daemon {daemon_version}" if daemon_version != "unknown" else ""
            print(f"Cua Driver: {driver['version']}{loaded} ({driver['daemon']}; {grants})")
        print("T3 background service:", "running" if mac["t3_running"] else "not confirmed")
        if tools["tailscale"] == "found":
            messages = runpy.run_path(str(MAC / "tailnet.py"))["messages"]
            print(*messages(mac["tailnet"]), sep="\n")
        print("Console lock:", mac["screen"], flush=True)
        subprocess.run(["/bin/sh", str(MAC / "awake"), "status"], check=True)
    print("\nAccount access and desktop permissions require separate checks.")


if __name__ == "__main__":
    main()
