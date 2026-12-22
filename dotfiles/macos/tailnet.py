"""Check Tailscale on a Mac. Only the opt-in login job may start it."""

import json
import subprocess
import sys
import time


def query(cli, *args):
    output = subprocess.check_output(
        [cli, *args, "--json"], stderr=subprocess.DEVNULL, timeout=8
    )
    return json.loads(output)


def observe(cli, status):
    if status["BackendState"] != "Running":
        return "login" if status["BackendState"] == "NeedsLogin" else "stopped"
    serve = query(cli, "serve", "status") or {}
    if not (serve.get("TCP") or {}).get("443", {}).get("HTTPS"):
        return "no_https"
    host = status["Self"]["DNSName"].rstrip(".")
    return "matched" if host + ":443" in (serve.get("Web") or {}) else "mismatch"


def messages(state):
    if state in ("login", "stopped"):
        return ["Tailscale: not running. Check the connection on this Mac."]
    if state == "unknown":
        return ["Tailscale: could not verify local status."]
    lines = ["Tailscale: running locally. Verify access from a second device."]
    if state == "mismatch":
        lines.append("Tailscale Serve: check the HTTPS name against MagicDNS and saved T3 links.")
    elif state == "matched":
        lines.append("Tailscale Serve: HTTPS name matches MagicDNS.")
    else:
        lines.append("Tailscale Serve: no HTTPS listener on port 443.")
    return lines


def check(cli, login=False):
    status = query(cli, "status", "--peers=false")
    state = status["BackendState"]
    if login:
        if state == "Running":
            return True
        if (
            state != "Stopped"
            or status.get("HaveNodeKey") is not True
            or status.get("AuthURL")
            or (status.get("Self") or {}).get("Expired")
        ):
            return False
        # Bare 'up' preserves the current profile, hostname and route settings.
        subprocess.run(
            [cli, "up"],
            check=True,
            timeout=30,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return query(cli, "status", "--peers=false")["BackendState"] == "Running"

    state = observe(cli, status)
    print(*messages(state), sep="\n")
    return state in ("matched", "no_https")


if __name__ == "__main__":
    login = sys.argv[1:] == ["--login"]
    cli = "tailscale"
    if login:
        # Give the native login item and Wi-Fi a chance to start first.
        time.sleep(30)
        cli = "/Applications/Tailscale.app/Contents/MacOS/Tailscale"
    try:
        sys.exit(0 if check(cli, login) else 1)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        print("Tailscale: could not verify local status.")
        sys.exit(1)
