---
name: browser-test-flow
description: Run a scripted browser check (sign in, navigate, fill, verify) with playwright-cli and report PASS/FAIL per step with evidence. Use when asked to test, verify or smoke-check a web flow in a real browser.
---

# Browser test flow

A disciplined way to drive a browser check through `playwright-cli` without wasting context or guessing.

## Rhythm

1. **Open** the start URL: `playwright-cli open <url>`. Only hosts allowed by the `qa-browser` guard will open (see below).
2. **Snapshot before you act.** Run `playwright-cli snapshot` and read the YAML it points to. Take element refs (`e3`, `e12`) only from the *latest* snapshot. Never guess a ref.
3. **Act by ref**: `fill <ref> "<text>"`, `click <ref>`, `select <ref> <value>`. Run exactly one `playwright-cli` command per shell call. Don't chain it with `;`, `&&` or other commands (`ls`, `cat`): chained commands often need extra permission and cost a round trip. The CLI prints the paths of the files it writes, so you don't need to list them.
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
