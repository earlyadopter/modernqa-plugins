#!/bin/bash
# usage: trace.sh <cli|flow> — one run with a full stream-json tool trace, to see how the agent read the snapshot
S="$(cd "$(dirname "$0")" && pwd)"; B=$S/tools/node_modules/.bin; cfg=$1
TASK="$(cat "$S/task.txt")"; mkdir -p "$S/results/traces"; out=$S/results/traces/$cfg-trace.jsonl
common=(--output-format stream-json --verbose --model sonnet --setting-sources project --strict-mcp-config --no-session-persistence)
case $cfg in
  cli)  mkdir -p "$S/proj_cli"; cd "$S/proj_cli" || exit 1
        PATH=$B:$PATH env -u ENABLE_TOOL_SEARCH claude -p "$TASK Use the playwright-cli skill." "${common[@]}" --mcp-config "$S/empty-mcp.json" --allowedTools "Bash(playwright-cli:*)" "Read" "Skill" < /dev/null > "$out" ;;
  flow) mkdir -p "$S/proj_flow"; cd "$S/proj_flow" || exit 1
        PATH=$B:$PATH env -u ENABLE_TOOL_SEARCH claude -p "/qa-browser:browser-test-flow $TASK" "${common[@]}" --mcp-config "$S/empty-mcp.json" --plugin-dir "${QA_BROWSER_PLUGIN:-$S/../../plugins/qa-browser}" --allowedTools "Bash(playwright-cli:*)" "Read" "Skill" < /dev/null > "$out" ;;
esac
python3 -I - "$out" <<'EOF'
import json, sys
for line in open(sys.argv[1]):
    e = json.loads(line)
    if e.get('type') == 'assistant':
        for c in e['message']['content']:
            if c.get('type') == 'tool_use':
                print('CALL', c['name'], json.dumps(c['input'])[:160])
    elif e.get('type') == 'user' and isinstance(e['message'].get('content'), list):
        for c in e['message']['content']:
            if c.get('type') == 'tool_result':
                print('   -> result chars', len(json.dumps(c.get('content'))))
    elif e.get('type') == 'result':
        u = e['usage']
        print('TOTAL input', u['input_tokens'] + u['cache_creation_input_tokens'] + u['cache_read_input_tokens'], 'turns', e['num_turns'])
EOF
