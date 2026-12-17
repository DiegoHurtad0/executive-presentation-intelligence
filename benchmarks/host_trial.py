"""Run one synthetic packet with the canonical skill in a temporary project."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("host", choices=["claude", "codex"])
parser.add_argument("binary", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
binary = args.binary.resolve()
args.output.mkdir(parents=True, exist_ok=False)
prompt = (ROOT / "benchmarks/host-prompt.txt").read_text()
with tempfile.TemporaryDirectory(prefix="epi-turn-") as folder:
    work = Path(folder)
    subprocess.run(["git", "init", "-q", folder], check=True)
    location = ".claude" if args.host == "claude" else ".agents"
    skill = work / location / "skills" / "executive-presentation-intelligence"
    skill.mkdir(parents=True)
    for name in ["SKILL.md", "LICENSE"]:
        shutil.copy(ROOT / name, skill / name)
    for name in ["references", "assets", "scripts"]:
        shutil.copytree(
            ROOT / name, skill / name, ignore=shutil.ignore_patterns("__pycache__")
        )
    shutil.copytree(
        ROOT / "examples/campaign",
        skill / "examples/campaign",
        ignore=shutil.ignore_patterns("proofs"),
    )
    shutil.copy(ROOT / "benchmarks/experiment/source.md", work / "source.md")
    if args.host == "codex":
        command = [
            str(binary),
            "exec",
            "--ephemeral",
            "--sandbox",
            "read-only",
            "--json",
            "-o",
            str((args.output / "answer.txt").resolve()),
            prompt,
        ]
    else:
        command = [
            str(binary),
            "-p",
            "--no-session-persistence",
            "--setting-sources",
            "project",
            "--strict-mcp-config",
            "--mcp-config",
            '{"mcpServers":{}}',
            "--tools",
            "Read,Skill",
            "--allowedTools",
            "Read,Skill",
            "--output-format",
            "stream-json",
            "--verbose",
            prompt,
        ]
    with (args.output / "events.jsonl").open("w") as out, (
        args.output / "stderr.txt"
    ).open("w") as err:
        result = subprocess.run(command, cwd=work, stdout=out, stderr=err, timeout=240)
    if args.host == "claude":
        for line in (args.output / "events.jsonl").read_text().splitlines():
            event = json.loads(line)
            if event.get("type") == "result":
                (args.output / "answer.txt").write_text(event.get("result", ""))
    print(f"{args.host}: exit {result.returncode}")
    raise SystemExit(result.returncode)
