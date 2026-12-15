#!/usr/bin/env python3
import json
import re
import sys

data = json.load(sys.stdin)
cmd = data.get("tool_input", {}).get("command", "") or ""

pattern = re.compile(r"(?:^|[;&|(`\n]|\$\(|\b(?:sudo|xargs|exec|command|env|time|nohup)\s+)\s*(?:\S*/)?rm(?=\s|$|;|&|\|)")

if pattern.search(cmd):
    print(json.dumps({"decision": "block", "reason": "The 'rm' shell command is blocked by project policy."}))
    print("Blocked: 'rm' is not allowed.", file=sys.stderr)
    sys.exit(2)
sys.exit(0)
