# qa-browser

Browser testing for coding agents in Claude Code: drive a real browser with the Playwright CLI, run checks in a disciplined snapshot-then-refs rhythm, and keep the agent off hosts you haven't allowed.

## What's inside

| Component | Name in Claude Code | What it does |
|---|---|---|
| Skill | `/qa-browser:playwright-cli` | Microsoft's Playwright CLI skill, vendored unmodified (Apache-2.0) |
| Skill | `/qa-browser:browser-test-flow` | Snapshot → act by ref → re-snapshot → verify against snapshot text → evidence → PASS/FAIL table |
| Hook | `PreToolUse` guard | Blocks `playwright-cli` commands and Playwright MCP navigation to any host not in `QA_BROWSER_ALLOWED_HOSTS` |

## Requirements

- The Playwright CLI on `PATH`: `npm install -g @playwright/cli@latest` (the plugin ships instructions, not the binary)
- `python3` on `PATH` (for the guard hook)

## Install

```
/plugin marketplace add earlyadopter/modernqa-plugins
/plugin install qa-browser@modernqa
```

## Allowed hosts

By default the agent may open only `localhost`, `127.0.0.1`, `::1` and `0.0.0.0`. To allow more, set a comma-separated list before starting Claude Code. A leading `.` or `*.` allows subdomains:

```bash
export QA_BROWSER_ALLOWED_HOSTS="localhost,127.0.0.1,staging.example.com,.qa.example.internal"
```

The guard is a safety net, not a sandbox. It checks URLs in `playwright-cli` commands and in Playwright MCP navigation calls. It cannot see a URL the page itself navigates to, or one hidden in a script file.

## Usage

```
/qa-browser:browser-test-flow Sign in at http://localhost:3000/login as test@example.com / secret, open Settings, verify the heading "Settings"
```

In our benchmarks (n=3, version 0.1.1), this skill finished an 8-step flow in 6–7 turns at a median of ~179k input tokens, against ~209k for the bare CLI skill, and a 500-row-table check in 6 turns at ~151k, against ~170k. Version 0.1.0, which forbade chaining commands, cost 2.1x and 1.9x the bare CLI on the same tasks. Details: [`token-2026-11`](../../benchmarks/token-2026-11/), [`token-2026-11-large`](../../benchmarks/token-2026-11-large/).
