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

On our 8-step benchmark flow (n=3), this skill finished in 5–7 turns and a median of ~129k input tokens, against 7–8 turns and ~209k for the bare CLI skill. Details are in [`benchmarks/`](../../benchmarks/token-2026-11/).
