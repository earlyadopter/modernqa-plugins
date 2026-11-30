---
name: browser-test-flow
description: Run a scripted browser check (sign in, navigate, fill, verify) with playwright-cli and report PASS/FAIL per step with evidence. Use when asked to test, verify or smoke-check a web flow in a real browser.
---

# Browser test flow

A disciplined way to drive a browser check through `playwright-cli` without wasting context or guessing.

## Rhythm

1. **Open** the start URL: `playwright-cli open <url>`. Only hosts allowed by the `qa-browser` guard will open (see below).
2. **Snapshot before you act.** Run `playwright-cli snapshot` and read the YAML it points to. Take element refs (`e3`, `e12`) only from the *latest* snapshot. Never guess a ref.
   **Large pages** (long tables, feeds, big snapshot files): don't read or grep the whole snapshot. Ask for what the check needs: `playwright-cli find "<text>"` returns the matching nodes with their refs, and `playwright-cli --raw eval "<js>"` returns one value (a row's text, a status message, a count). Quote that output as evidence.
3. **Act by ref**: `fill <ref> "<text>"`, `click <ref>`, `select <ref> <value>`. When you already know the next few steps from the current snapshot (fill, fill, click), run them in one shell call joined with `&&`: every extra call is another full round trip. Chain only `playwright-cli` commands. Never add `ls`, `cat`, `grep` or `;`: mixed commands need extra permission and a denied call costs a turn. The CLI prints the paths of the files it writes, so you don't need to list them.
4. **Re-snapshot after anything that changes the page** (navigation, submit, dialog) before you use any ref again.
5. **Verify against the snapshot text**, not against your expectations. Quote the exact text you matched.
6. **Evidence**: `playwright-cli screenshot` at the end, plus one at each failure. Report the file paths. Don't load the images into context.
7. **Close** the browser: `playwright-cli close`.

## When something fails

- Stale or missing ref: re-snapshot once, find the element by role and name, and retry once. If it still fails, mark the step FAIL. Don't loop.
- Unexpected page (error, login wall): snapshot it, screenshot it, mark FAIL, and stop dependent steps (mark them BLOCKED).
- Console errors: report them, and say whether they affected a check.

## Report

End with a table, one row per requested check:

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | … | PASS / FAIL / BLOCKED | quoted text or file path |

Then a one-line summary. Don't write test files unless asked to. This skill is for driving the browser directly.
