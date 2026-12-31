#!/bin/bash
# ./run.sh NAME "mission" [skill]    One mission without a window. Everything is saved in runs/NAME.
cd "$(dirname "$0")"
out="$PWD/runs/$1"
mkdir -p "$out"
printf '%s' "$2" > "$out/prompt.txt"
echo '{"mcpServers": {"body": {"command": "python3", "args": ["body.py"], "env": {"ROBOT_LOG": "'"$out"'"}}}}' > "$out/body.json"
claude -p "$2" --mcp-config "$out/body.json" --strict-mcp-config --tools "${3:+Skill}" \
  --allowedTools mcp__body__look mcp__body__move Skill --output-format stream-json --verbose < /dev/null |
  python3 -uc 'import sys, json
for line in sys.stdin:
    print(json.dumps({"ev": json.loads(line)}), flush=True)' > "$out/log.jsonl"
echo "saved in $out"
