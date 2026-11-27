#!/bin/bash
# usage: run.sh <config> <rep>
S="$(cd "$(dirname "$0")" && pwd)"; B=$S/tools/node_modules/.bin; cfg=$1; rep=$2
TASK="$(cat $S/task.txt)"
echo "{\"mcpServers\":{\"playwright\":{\"command\":\"$B/playwright-mcp\",\"args\":[\"--headless\",\"--isolated\"]}}}" > $S/mcp.json
for d in cli mcp_ts mcp_nots base; do mkdir -p $S/proj_$d; done
mkdir -p $S/proj_cli/.claude/skills && cp -r $S/tools/node_modules/playwright-core/lib/tools/skills/playwright-cli $S/proj_cli/.claude/skills/; out=$S/results/$cfg-$rep.json; mkdir -p $S/results
common=(--output-format json --model sonnet --setting-sources project --strict-mcp-config --no-session-persistence)
case $cfg in
  cli)     cd $S/proj_cli; rm -rf .playwright-cli
           PATH=$B:$PATH env -u ENABLE_TOOL_SEARCH claude -p "$TASK Use the playwright-cli skill." "${common[@]}" --mcp-config $S/empty-mcp.json --allowedTools "Bash(playwright-cli:*)" "Read" "Skill" < /dev/null > $out ;;
  mcp_ts)  cd $S/proj_mcp_ts
           env -u ENABLE_TOOL_SEARCH claude -p "$TASK Use the Playwright MCP tools." "${common[@]}" --mcp-config $S/mcp.json --allowedTools "mcp__playwright__*" < /dev/null > $out ;;
  mcp_nots) cd $S/proj_mcp_nots
           ENABLE_TOOL_SEARCH=false claude -p "$TASK Use the Playwright MCP tools." "${common[@]}" --mcp-config $S/mcp.json --allowedTools "mcp__playwright__*" < /dev/null > $out ;;
  flow)    # needs the qa-browser plugin: QA_BROWSER_PLUGIN=/path/to/modernqa-plugins/plugins/qa-browser
           mkdir -p $S/proj_flow; cd $S/proj_flow; rm -rf .playwright-cli
           PATH=$B:$PATH env -u ENABLE_TOOL_SEARCH claude -p "/qa-browser:browser-test-flow $TASK" "${common[@]}" --mcp-config $S/empty-mcp.json --plugin-dir "${QA_BROWSER_PLUGIN:-$S/../../plugins/qa-browser}" --allowedTools "Bash(playwright-cli:*)" "Read" "Skill" < /dev/null > $out ;;
  base)    cd $S/proj_base
           env -u ENABLE_TOOL_SEARCH claude -p "Reply with the single word OK." "${common[@]}" --mcp-config $S/empty-mcp.json < /dev/null > $out ;;
esac
python3 -c "
import json,sys; d=json.load(open('$out')); u=d.get('usage',{})
tot=u.get('input_tokens',0)+u.get('cache_creation_input_tokens',0)+u.get('cache_read_input_tokens',0)
print('$cfg-$rep', 'turns=',d.get('num_turns'),'in=',u.get('input_tokens'),'cache_w=',u.get('cache_creation_input_tokens'),'cache_r=',u.get('cache_read_input_tokens'),'out=',u.get('output_tokens'),'total_in=',tot,'cost=',round(d.get('total_cost_usd',0),4),'err=',d.get('is_error'))
print('  result:', (d.get('result') or '')[-300:].replace(chr(10),' '))"
