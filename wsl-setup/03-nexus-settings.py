"""Copy the project's Nexus Claude Code settings into the WSL distro's user settings.

Reads E:/1Hackathon2026/ultra-fast-buildathon/.claude/settings.local.json and writes
the same "env" and "model" to stdout as a JSON object, for piping into the distro
(wsl -d timber -- sh -c 'mkdir -p ~/.claude && cat > ~/.claude/settings.json').
The key is never printed to the terminal: stdout goes straight into the pipe.
"""
import json
import sys

SRC = "E:/1Hackathon2026/ultra-fast-buildathon/.claude/settings.local.json"

with open(SRC, encoding="utf-8") as f:
    src = json.load(f)

out = {
    "env": src["env"],
    "model": src.get("model", "auto[1m]"),
}
sys.stdout.write(json.dumps(out, indent=2))
