"""Check the canonical skill's portable metadata and relative resource links."""
import argparse
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]


def validate(root: Path) -> list[str]:
    root = root.resolve()
    content = (root / "SKILL.md").read_text(encoding="utf-8")
    match = re.fullmatch(r"---\n(.+?)\n---\n(.*)", content, flags=re.DOTALL)
    if not match:
        return ["missing YAML frontmatter"]
    frontmatter, body = match.groups()
    metadata = yaml.safe_load(frontmatter)
    if not isinstance(metadata, dict):
        return ["frontmatter must be a mapping"]
    errors = []
    name = metadata.get("name")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64 or name != root.name:
        errors.append("invalid skill name or directory-name mismatch")
    description = metadata.get("description")
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
        errors.append("invalid skill description")
    if set(metadata) - {"name", "description", "license", "compatibility", "metadata"}:
        errors.append("unexpected frontmatter field for this portable skill")
    if not body.strip():
        errors.append("skill body is empty")
    for target in re.findall(r"\]\(([^)]+)\)", body):
        if target.startswith(("https://", "#")):
            continue
        path = (root / target.split("#", 1)[0]).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            errors.append(f"missing or out-of-tree skill resource: {target}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        errors = validate(args.root)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        errors = [str(exc)]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"{args.root}: portable skill checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
