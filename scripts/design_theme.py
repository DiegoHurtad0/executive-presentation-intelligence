"""Resolve the versioned design contract without loading a presentation runtime."""

import argparse
import json
from pathlib import Path

TOKENS = Path(__file__).resolve().parents[1] / "design_tokens_proposed.json"


def theme(palette="A"):
    data = json.loads(TOKENS.read_text())
    palette_values = data["palettes"][palette]
    colors = {
        role: palette_values[name]
        for role, name in data["palette_roles"][palette].items()
    }
    for role, entry in data["cross_format"]["interval_colors"].items():
        colors[role] = colors[entry[1:]] if entry.startswith("@") else entry
    colors.update({k: v["text"] for k, v in data["semantic"].items()})
    return dict(
        version=data["version"],
        palette=palette,
        colors=colors,
        spacing=data["cross_format"]["spacing"],
        typography=data["typography"],
        alignment=data["cross_format"]["alignment"],
        hierarchy=data["cross_format"]["hierarchy"],
        number_format=data["cross_format"]["number_format"],
        accessibility=data["cross_format"]["accessibility"],
    )


def css(t):
    items = {k.replace("_", "-"): v for k, v in t["colors"].items()}
    items.update(
        {
            "font-body": t["typography"]["primary_font"] + ", sans-serif",
            "font-editorial": t["typography"]["optional_display_font"] + ", serif",
            "space": str(t["spacing"]["unit_px"]) + "px",
            "measure": str(t["spacing"]["web_measure_rem"]) + "rem",
        }
    )
    return (
        ":root {\n" + "".join(f"  --epi-{k}: {v};\n" for k, v in items.items()) + "}\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("palette", choices=list("ABCDEF"))
    p.add_argument("--format", choices=["css", "json"], default="css")
    args = p.parse_args()
    t = theme(args.palette)
    print(css(t) if args.format == "css" else json.dumps(t, indent=2))
