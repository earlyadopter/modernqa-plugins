# modernqa: QA plugins for Claude Code

A Claude Code plugin marketplace for QA and test automation, started in November 2026 by Yuri Syuganov as the companion to the book *Agent Skills for Browser Automation* and the free course at [modernqacourse.com](https://modernqacourse.com).

```
/plugin marketplace add earlyadopter/modernqa-plugins
/plugin install qa-browser@modernqa
```

## Plugins

| Plugin | What it gives your agent |
|---|---|
| [`qa-browser`](plugins/qa-browser) | Playwright CLI skill, a snapshot-then-refs `browser-test-flow` skill, and a hook that blocks navigation to hosts you haven't allowed |
| [`qa-browser-mcp`](plugins/qa-browser-mcp) | Opt-in Playwright MCP server, for agents that can't use a shell |

Anthropic's official marketplace already has a `playwright` plugin, which is the Playwright MCP server only. `qa-browser` covers what that plugin doesn't: the CLI skill, the test-flow skill and the host guard.

## Measured, not asserted

[`benchmarks/token-2026-11`](benchmarks/token-2026-11) holds a reproducible token benchmark: an 8-step browser test, 3 runs per configuration, on Claude Code 2.1.332 with Sonnet.

| Configuration | Median input tokens |
|---|---|
| Playwright MCP, tool search off | ~480k |
| Playwright MCP, tool search on (default) | ~211k |
| Playwright CLI skill | ~209k |
| Playwright CLI + `browser-test-flow` 0.1.1 | ~179k |

A second benchmark, [`benchmarks/token-2026-11-large`](benchmarks/token-2026-11-large), repeats the comparison on a 500-row table (169 KB snapshot): CLI ~170k, MCP with tool search ~230k, MCP without ~471k, CLI + `browser-test-flow` 0.1.1 ~151k.

On a current stack, the transport choice mattered less than whether tool search was on and how the skill was written. The CLI's edge appears on data-heavy pages, where the agent pulls single values with `find` and `eval` instead of reading the whole snapshot. Read the limits in each benchmark README before quoting these numbers.

## Development

```bash
python3 -m unittest discover -s tests -v          # guard-hook tests
claude plugin validate --strict .                  # marketplace manifest
claude plugin validate --strict plugins/qa-browser
scripts/refresh-vendored-skill.sh                  # re-vendor Microsoft's playwright-cli skill
```

The vendored `playwright-cli` skill is © Microsoft, Apache-2.0 (see its `LICENSE` and `NOTICE`). Everything else in this repository is Apache-2.0 as well.

Contributions of QA plugins are welcome: open an issue describing the plugin first.
