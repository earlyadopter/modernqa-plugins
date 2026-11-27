# qa-browser-mcp

An opt-in Playwright MCP server (`@playwright/mcp`, headless, isolated profile) for environments where the agent can't use the Playwright CLI.

Prefer [`qa-browser`](../qa-browser) wherever the agent has a shell. With Claude Code's default tool search, Playwright MCP 0.0.86 cost about the same tokens as the CLI skill in our benchmark. With `ENABLE_TOOL_SEARCH=false` it cost 2.3x as much.

## Install

```
/plugin marketplace add earlyadopter/modernqa-plugins
/plugin install qa-browser-mcp@modernqa
/plugin install qa-browser@modernqa   # recommended: adds the allowed-hosts guard for MCP navigation too
```

The server starts when the plugin is enabled. Its tools appear as `mcp__plugin_qa-browser-mcp_playwright__browser_*`.

Anthropic's official marketplace also has a `playwright` plugin with the same MCP server. Install one or the other, not both.
