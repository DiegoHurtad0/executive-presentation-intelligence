"""Request Claude Code's SDK initialization inventory without a model turn."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

binary = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory(prefix="epi-claude-") as base:
    folder = Path(base)
    work = folder / "project"
    skills = work / ".claude/skills"
    skills.mkdir(parents=True)
    (skills / root.name).symlink_to(root, target_is_directory=True)
    config = folder / "config"
    config.mkdir()
    request = {"type": "control_request", "request_id": "epi", "request": {"subtype": "initialize"}}
    proc = subprocess.run(
        [str(binary), "-p", "--input-format", "stream-json", "--output-format", "stream-json",
         "--verbose", "--setting-sources", "project", "--strict-mcp-config",
         "--mcp-config", '{"mcpServers":{}}', "--no-session-persistence", "--tools", ""],
        input=json.dumps(request) + "\n", cwd=work, text=True, capture_output=True, timeout=30,
        env={**os.environ, "CLAUDE_CONFIG_DIR": str(config), "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"})
    for line in proc.stdout.splitlines():
        message = json.loads(line)
        if message.get("type") == "control_response":
            response = message["response"].get("response", {})
            names = [entry["name"] for entry in response.get("commands", [])]
            if root.name in names:
                print("Claude Code advertised the project skill in SDK initialization")
                break
    else:
        raise SystemExit(f"canonical skill missing from initialization response (exit {proc.returncode})")
