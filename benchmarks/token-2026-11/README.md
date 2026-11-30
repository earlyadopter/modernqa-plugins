# Token benchmark: Playwright CLI skill vs Playwright MCP (tool search on/off)

Run on 2026-11-27 for book 01, Part III (`content/en/01-agent-skills-browser-automation/03-skills-vs-mcp/02-token-budget-analysis.md`).

## Setup (versions used)

- Claude Code 2.1.332, `--model sonnet`, headless (`claude -p --output-format json`), `--setting-sources project --strict-mcp-config --no-session-persistence`
- `@playwright/cli` 0.1.25 (Playwright 1.66.0-alpha-2026-11-18), `@playwright/mcp` 0.0.86 (25 tools, ~22 KB of schemas ≈ 5.6k tokens)
- Fixture: `site/`, three static pages (login form, dashboard with a 40-row table, profile form), served on :8765
- Task: `task.txt` (8 steps: sign in, verify, navigate, edit, save, verify, screenshot, close)

```bash
cd planning/benchmarks/token-2026-11
npm --prefix tools i @playwright/cli@0.1.25 @playwright/mcp@0.0.86
python3 -m http.server 8765 --directory site &
./run.sh base 1; for r in 1 2 3; do for c in cli mcp_ts mcp_nots; do ./run.sh $c $r; done; done
```

Configs: `cli` = playwright-cli SKILL.md in `.claude/skills/`, Bash + Read only, no MCP; `mcp_ts` = Playwright MCP, tool search default (on); `mcp_nots` = Playwright MCP, `ENABLE_TOOL_SEARCH=false`; `base` = one-turn "Reply OK", which measures Claude Code's fixed context.

## Results (total input tokens = input + cache writes + cache reads, summed over the session)

| Config | n | Median input tokens | Range | Turns | Cost (USD) |
|---|---|---|---|---|---|
| Baseline (1 turn, no browser) | 1 | 18,777 | — | 1 | 0.029 |
| CLI skill | 3 | 208,555 | 172,629–208,864 | 7–8 | 0.067–0.101 |
| MCP, tool search on | 3 | 210,829 | 210,588–240,132 | 15 | 0.088–0.120 |
| MCP, tool search off | 3 | 480,269 | 480,087–481,137 | 13–14 | 0.102–0.265 |
| CLI + `browser-test-flow`, uncommitted draft (27 Nov) | 3 | 129,118 | 128,198–190,768 | 5–7 | 0.067–0.107 |
| CLI + `browser-test-flow` 0.1.0 + large-page rule, no chaining (29 Nov) | 3 | 440,802 | 407,377–443,952 | 15 | 0.138–0.146 |
| CLI + `browser-test-flow` **0.1.1** (29 Nov) | 3 | 179,213 | 177,268–179,231 | 6–7 | 0.105–0.112 |

All 9 browser runs passed all 8 checks. Raw JSON is in `results/`.

A first set of CLI runs (`results/invalid-skill-denied/`, median 255,646) is **invalid**: `--allowedTools` omitted `Skill`, so each run's Skill call was denied and the agent read SKILL.md by hand, which cost an extra round trip. Those runs were re-done with `Skill` allowed.

## Findings

1. **Tool search halves MCP's cost.** Off: ~480k; on: ~211k (−56%). Turning it off puts Playwright MCP's ~5.6k-token schema set into every request.
2. **With tool search on, MCP and the CLI skill cost the same** on this fixture (median 211k vs 209k, within 1%; the CLI's best run was 173k). Without tool search, MCP cost 2.3x the CLI. The book's "CLI ≈ 4x cheaper" did not reproduce on either setting.
3. **Why: Playwright MCP 0.0.86 is disk-first too.** With the default `--snapshot-mode full`, tool responses carry a *link* to a `.playwright-mcp/page-*.yml` snapshot, not the tree. Probe: `browser_snapshot` on the dashboard returned 371 chars (~92 tokens) and wrote a 14,232-byte YAML file. The "MCP streams the accessibility tree inline on every action" mechanism no longer holds for current Playwright MCP.
4. Totals are dominated by Claude Code's fixed per-request context (~19k tokens, mostly cache reads), so **turn count drives cost**. The CLI finished in 7–8 turns against MCP's 15, but each CLI turn carried more context (its ~1,940-word SKILL.md plus Bash/Read round trips). The two effects cancelled out.

5. **Skill design moved cost more than transport did.** A first, uncommitted draft of the procedural skill (`browser-test-flow`: snapshot → act by ref → re-snapshot → verify → evidence → table) measured ~129k (5–7 turns). One of its runs lost two turns to a chained `playwright-cli close; ls …` command that the permission rules rejected, so the published 0.1.0 forbade chaining altogether. Re-measured on 29 Nov, that rule turned every fill and click into its own turn: **~441k, 15 turns, 2.1x the bare CLI**. Version 0.1.1 allows `&&` between `playwright-cli` commands (and only those) and adds a large-page rule: **~179k, 6–7 turns, 14% below the bare CLI**. The 129k draft was not preserved, so treat that number as unreproducible. See [`token-2026-11-large`](../token-2026-11-large) for the data-heavy page.

The `flow` config ran from the `qa-browser` plugin (`--plugin-dir plugins/qa-browser`, prompt prefixed with `/qa-browser:browser-test-flow`), with the same allowed tools as `cli`.

## Limits

- Small fixture (largest snapshot ~3.5k tokens). Large, data-heavy pages could change the balance.
- n=3 per config, one model (Sonnet), one client version. Cost varies with prompt-cache state (first run of each config pays cache writes).
- Not comparable one-to-one with Microsoft's ~114k vs ~27k figure, whose client, model and Playwright versions are not stated.
