"""Replay one archived treatment verbatim on a freshly authenticated host."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("case", choices=["checkout", "holdout", "depot"])
parser.add_argument(
    "arm",
    choices=[
        "generic",
        "previous",
        "verified",
        "free",
        "structured",
        "registry",
        "constrained",
    ],
)
parser.add_argument("out", type=Path)
parser.add_argument("--host", choices=["codex", "claude"], default="codex")
parser.add_argument("--model", default=None)
parser.add_argument("--binary", type=Path)
args = parser.parse_args()
frozen = (
    HERE.parents[1] / "ingestion/depot" if args.case == "depot" else HERE / args.case
) / args.arm
if not (frozen / "prompt.txt").is_file():
    parser.error("no frozen prompt for this case and treatment")
prompt = (frozen / "prompt.txt").read_bytes()
settings = json.loads((frozen / "settings.json").read_text())
if sha256(prompt).hexdigest() != settings["prompt_sha256"]:
    parser.error("the frozen prompt differs from the recorded input")
schema = frozen / "output-schema.json"
if "schema_sha256" in settings:
    if (
        args.host != "codex"
        or sha256(schema.read_bytes()).hexdigest() != settings["schema_sha256"]
    ):
        parser.error(
            "the constrained treatment requires its frozen Codex output schema"
        )
binary = str(args.binary.resolve()) if args.binary else shutil.which(args.host)
if not binary:
    parser.error("missing host binary")
model = args.model or (settings["model"] if args.host == "codex" else "sonnet")
args.out.mkdir(parents=True, exist_ok=False)
answer = (args.out / "answer.txt").resolve()
events = args.out / "events.jsonl"
settings.update(model=model, host=args.host)
if args.host == "codex":
    command = [
        binary,
        "exec",
        "--ephemeral",
        "--skip-git-repo-check",
        "--sandbox",
        "read-only",
        "-m",
        model,
        "-c",
        'model_reasoning_effort="medium"',
        "--json",
        *(["--output-schema", str(schema)] if "schema_sha256" in settings else []),
        "-o",
        str(answer),
        "-",
    ]
else:
    command = [
        binary,
        "-p",
        "--model",
        model,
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
(args.out / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")
with tempfile.TemporaryDirectory() as cwd, events.open("wb") as log:
    subprocess.run(command, input=prompt, cwd=cwd, stdout=log, check=True, timeout=360)
if args.host == "claude":
    result = json.loads(events.read_text())
    if result.get("is_error") or not isinstance(result.get("result"), str):
        raise ValueError("Claude did not return a model answer")
    answer.write_text(result["result"])
