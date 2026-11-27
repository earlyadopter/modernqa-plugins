"""Tests for plugins/qa-browser/scripts/guard_hosts.py (run: python3 -m unittest discover tests)."""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "plugins/qa-browser/scripts/guard_hosts.py"


def run(event, allowed=None):
    env = {k: v for k, v in os.environ.items() if k != "QA_BROWSER_ALLOWED_HOSTS"}
    if allowed is not None:
        env["QA_BROWSER_ALLOWED_HOSTS"] = allowed
    p = subprocess.run([sys.executable, "-I", str(SCRIPT)], input=json.dumps(event),
                       capture_output=True, text=True, env=env)
    return p.returncode, p.stderr


def bash(cmd):
    return {"tool_name": "Bash", "tool_input": {"command": cmd}}


def nav(url, tool="mcp__playwright__browser_navigate"):
    return {"tool_name": tool, "tool_input": {"url": url}}


class GuardHosts(unittest.TestCase):
    ALLOW = [
        (bash("playwright-cli open http://localhost:8765/login.html"), None),
        (bash("playwright-cli goto http://127.0.0.1:3000/"), None),
        (bash("playwright-cli -s=a open http://[::1]:8080/"), None),
        (bash("ls -la && echo https://example.com"), None),  # not a playwright-cli command
        (bash("curl https://example.com"), None),
        (bash("playwright-cli snapshot"), None),  # no URL
        (bash("playwright-cli open https://staging.acme.test/"), "staging.acme.test"),
        (bash("playwright-cli open https://app.qa.acme.test/"), ".qa.acme.test"),
        (bash("playwright-cli open https://qa.acme.test/"), "*.qa.acme.test"),
        (nav("http://localhost:8765/"), None),
        (nav("https://staging.acme.test/x", "mcp__plugin_qa-browser-mcp_playwright__browser_navigate"),
         "staging.acme.test"),
        ({"tool_name": "Read", "tool_input": {"file_path": "/tmp/x"}}, None),
    ]
    BLOCK = [
        (bash("playwright-cli open https://www.acme.com/"), None),
        (bash("cd app && playwright-cli goto https://prod.acme.com/admin"), None),
        (bash("npx @playwright/cli open https://prod.acme.com"), None),
        (bash("npx -y @playwright/cli@latest open https://prod.acme.com"), None),
        (bash("playwright-cli open https://evil.acme.test.attacker.com/"), ".acme.test"),
        (bash("playwright-cli open https://localhost.attacker.com/"), None),
        (bash("playwright-cli open http://localhost:1/ && playwright-cli goto https://prod.acme.com"), None),
        (nav("https://prod.acme.com/"), None),
        (nav("https://prod.acme.com/", "mcp__plugin_qa-browser-mcp_playwright__browser_navigate"), None),
    ]

    def test_allowed(self):
        for event, allowed in self.ALLOW:
            with self.subTest(event=event, allowed=allowed):
                code, err = run(event, allowed)
                self.assertEqual(code, 0, err)

    def test_blocked(self):
        for event, allowed in self.BLOCK:
            with self.subTest(event=event, allowed=allowed):
                code, err = run(event, allowed)
                self.assertEqual(code, 2)
                self.assertIn("qa-browser guard: blocked", err)

    def test_bad_input_never_blocks(self):
        p = subprocess.run([sys.executable, "-I", str(SCRIPT)], input="not json",
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0)


if __name__ == "__main__":
    unittest.main()
