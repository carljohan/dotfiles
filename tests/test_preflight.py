import contextlib
import io
import json
import os
import plistlib
import runpy
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "dotfiles"
report = runpy.run_path(str(ROOT / "common/preflight.py"))["main"].__globals__
tailnet = runpy.run_path(str(ROOT / "macos/tailnet.py"))["check"].__globals__


class PreflightTests(unittest.TestCase):
    def test_machine_output_never_forwards_versions_names_or_paths(self):
        def read(*cmd):
            if cmd[0] == "claude":
                return None
            return b"private-canary"

        with (
            patch.object(sys, "platform", "linux"),
            patch.object(sys, "argv", ["test", "--json"]),
            patch("shutil.which", return_value="/private-canary"),
            patch.dict(report, read=read),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            report["main"]()
        data = json.loads(out.getvalue())
        self.assertNotIn("private-canary", out.getvalue())
        self.assertNotIn("mac", data)
        self.assertEqual(data["tools"]["claude"], "failed")
        self.assertEqual(data["tools"]["codex"], "ok")

    def test_off_path_does_not_launch(self):
        with patch("shutil.which", side_effect=[None, "/example"]), patch("subprocess.check_output") as run:
            self.assertEqual(report["tool_state"]("claude"), "off_path")
            run.assert_not_called()

    def test_probe_timeout_is_inconclusive(self):
        with patch("subprocess.check_output", side_effect=subprocess.TimeoutExpired("test", 5)):
            self.assertIsNone(report["read"]("test"))

    def test_mac_state_reports_cua_version_daemon_and_grants(self):
        def read(*cmd):
            if cmd == ("cua-driver", "--version"):
                return b"cua-driver 0.84.1\n"
            if cmd == ("cua-driver", "status"):
                return b"Cua Driver daemon is running\n"
            if cmd == ("cua-driver", "permissions", "status", "--json"):
                return b'{"accessibility":true,"screen_recording":false}'
            if cmd == ("cua-driver", "call", "health_report", "{}"):
                return b'{"driver_version":"0.84.0"}'
            if cmd[0] == "/bin/launchctl":
                return None
            return None

        with patch.dict(report, read=read):
            state = report["mac_state"]({"cua-driver": "found", "tailscale": "missing", "ardia": "missing"})

        self.assertEqual(
            state["cua_driver"],
            {
                "version": "0.84.1",
                "daemon_version": "0.84.0",
                "daemon": "running",
                "accessibility": True,
                "screen_recording": False,
            },
        )

    def test_lock_requires_matching_console_user_and_explicit_flag(self):
        user = {"kCGSSessionOnConsoleKey": True, "kCGSSessionUserIDKey": os.getuid()}

        def lock(**extra):
            raw = plistlib.dumps({"IOConsoleUsers": [{**user, **extra}]})
            with patch.dict(report, read=lambda *args: raw):
                return report["screen_lock"]()

        self.assertEqual(lock(), "unknown")
        self.assertEqual(lock(CGSSessionScreenIsLocked=True), "locked")
        self.assertEqual(lock(CGSSessionScreenIsLocked=False), "unlocked")
        self.assertEqual(lock(CGSSessionScreenIsLocked=True, kCGSSessionUserIDKey=-1), "unknown")

    def test_tailnet_reads_only_and_distinguishes_name_from_service(self):
        active = {"BackendState": "Running", "Self": {"DNSName": "device.test."}}
        serve = {"TCP": {"443": {"HTTPS": True}}, "Web": {"device.test:443": {}}}
        with patch("subprocess.run") as change, patch.dict(tailnet, query=lambda *_: serve):
            observe = tailnet["observe"]
            self.assertEqual(observe("ts", {"BackendState": "NeedsLogin"}), "login")
            self.assertEqual(observe("ts", {"BackendState": "Stopped"}), "stopped")
            self.assertEqual(observe("ts", active), "matched")
            serve["Web"].clear()
            self.assertEqual(observe("ts", active), "mismatch")
            serve["TCP"].clear()
            self.assertEqual(observe("ts", active), "no_https")
            change.assert_not_called()


if __name__ == "__main__":
    unittest.main()
