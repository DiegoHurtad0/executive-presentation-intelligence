"""Run either controlled prompt arm in an empty working directory with an inline packet."""

import argparse
import json
import shutil
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("arm", choices=["generic", "skill"])
parser.add_argument("out", type=Path)
parser.add_argument("--model", required=True)
parser.add_argument("--host", choices=["codex", "claude"], default="codex")
parser.add_argument("--binary", type=Path)
args = parser.parse_args()
binary = str(args.binary.resolve()) if args.binary else shutil.which(args.host)
if not binary:
    parser.error(f"missing {args.host} executable")
prompt = (HERE / "prompt.txt").read_text()
if args.arm == "skill":
    instructions = [
        "SKILL.md",
        "references/decision-workflow.md",
        "references/storyline.md",
        "references/contract.md",
    ]
    prompt += "\nApply the following skill and guidance.\n" + "\n".join(
        (ROOT / p).read_text() for p in instructions
    )
prompt += "\nSource packet\n" + (HERE.parent / "source.md").read_text()
args.out.mkdir(parents=True, exist_ok=False)
with tempfile.TemporaryDirectory() as project, (args.out / "events.jsonl").open(
    "w"
) as log:
    answer = (args.out / "answer.json").resolve()
    if args.host == "codex":
        command = [
            binary,
            "exec",
            "--ephemeral",
            "--skip-git-repo-check",
            "--sandbox",
            "read-only",
            "-m",
            args.model,
            "-c",
            'model_reasoning_effort="medium"',
            "--json",
            "-o",
            str((args.out / "answer.json").resolve()),
            "-",
        ]
    else:
        command = [
            binary,
            "-p",
            "--model",
            args.model,
            "--effort",
            "medium",
            "--no-session-persistence",
            "--strict-mcp-config",
            "--mcp-config",
            '{"mcpServers":{}}',
            "--setting-sources",
            "project",
            "--tools",
            "",
            "--output-format",
            "json",
        ]
    subprocess.run(
        command,
        input=prompt,
        cwd=project,
        text=True,
        stdout=log,
        timeout=360,
        check=True,
    )

if args.host == "claude":
    result = json.loads((args.out / "events.jsonl").read_text())
    if result.get("is_error") or not isinstance(result.get("result"), str):
        raise ValueError("Claude did not return a model answer")
    answer.write_text(result["result"])
