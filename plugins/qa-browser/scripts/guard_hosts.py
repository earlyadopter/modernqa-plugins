#!/usr/bin/env python3
"""PreToolUse guard: keep browser-automation agents on hosts you have allowed.

Checks `playwright-cli` commands run through Bash and Playwright MCP
navigation calls. Any http(s) URL whose host is not allowed blocks the tool
call (exit 2; the reason goes back to Claude on stderr).

Allowed hosts come from QA_BROWSER_ALLOWED_HOSTS (comma-separated; a leading
dot or "*." allows subdomains, e.g. "staging.example.com,.test.internal").
Default: localhost, 127.0.0.1, [::1], 0.0.0.0.
"""
import json
import os
import re
import sys
from urllib.parse import urlsplit

DEFAULT_HOSTS = "localhost,127.0.0.1,::1,0.0.0.0"
URL_RE = re.compile(r"""https?://[^\s'"`<>)]+""", re.IGNORECASE)
# playwright-cli as a command word: start of string or after a shell separator
CLI_RE = re.compile(r"(?:^|[\s;&|(])(?:playwright-cli|@playwright/cli(?:@\S*)?)(?:\s|$)")


def allowed_hosts():
    raw = os.environ.get("QA_BROWSER_ALLOWED_HOSTS") or DEFAULT_HOSTS
    return [h.strip().lower() for h in raw.split(",") if h.strip()]


def host_allowed(host, rules):
    host = host.lower().strip("[]")
    for rule in rules:
        rule = rule.strip("[]")
        if rule.startswith("*."):
            rule = rule[1:]
        if rule.startswith("."):
            if host == rule[1:] or host.endswith(rule):
                return True
        elif host == rule:
            return True
    return False


def urls_to_check(tool_name, tool_input):
    if tool_name == "Bash":
        command = tool_input.get("command", "") or ""
        if not CLI_RE.search(command):
            return []
        return URL_RE.findall(command)
    # Playwright MCP navigation tools (any server name containing "playwright")
    url = tool_input.get("url")
    return [url] if isinstance(url, str) else []


def main():
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return 0  # not our business; never break the session on bad input
    tool_name = event.get("tool_name", "")
    tool_input = event.get("tool_input") or {}
    rules = allowed_hosts()
    for url in urls_to_check(tool_name, tool_input):
        try:
            host = urlsplit(url).hostname or ""
        except ValueError:
            host = ""
        if not host_allowed(host, rules):
            print(
                f"qa-browser guard: blocked {url!r}. Host {host or '(unparseable)'!r} is not in "
                f"QA_BROWSER_ALLOWED_HOSTS ({', '.join(rules)}). Ask the user to add it to "
                "QA_BROWSER_ALLOWED_HOSTS if this host is intended.",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
