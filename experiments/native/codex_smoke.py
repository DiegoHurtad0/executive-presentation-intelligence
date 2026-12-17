"""Check local skill discovery without sending a model request."""
import json
from pathlib import Path
import subprocess
import tempfile
import threading

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory(prefix="epi-codex-") as temporary:
    work = Path(temporary)
    subprocess.run(["git", "init", "-q", temporary], check=True)
    skills = work / ".agents/skills"
    skills.mkdir(parents=True)
    (skills / root.name).symlink_to(root, target_is_directory=True)
    with subprocess.Popen(["codex", "app-server", "--stdio"], cwd=work, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        def send(message):
            proc.stdin.write(json.dumps(message) + "\n")
            proc.stdin.flush()

        deadline = threading.Timer(30, proc.kill)
        deadline.start()
        try:
            send({"id": 1, "method": "initialize", "params": {"clientInfo": {"name": "epi-smoke", "version": "1"}}})
            for line in proc.stdout:
                reply = json.loads(line)
                if reply.get("id") == 1 and "result" in reply:
                    send({"method": "initialized"})
                    send({"id": 2, "method": "skills/list", "params": {"cwds": [temporary], "forceReload": True}})
                elif reply.get("id") == 2:
                    groups = reply.get("result", {}).get("data", [])
                    matches = [s for group in groups for s in group["skills"]
                               if s["name"] == root.name and Path(s["path"]).resolve() == root / "SKILL.md"]
                    if len(matches) != 1:
                        raise SystemExit("canonical skill missing or ambiguous")
                    print("Codex discovered canonical SKILL.md in the temporary project")
                    break
            else:
                raise SystemExit("Codex server exited before discovery response")
        finally:
            proc.terminate()
            deadline.cancel()
