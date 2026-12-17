"""Two-page portrait operating report with selectable text, vector marks and source locators."""

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit


def render_report(b, rows, out, t, fonts):
    for name, filename in (
        ("Body", t["typography"]["primary_font"]),
        ("Bold", t["typography"]["primary_font"] + " Bold"),
        ("Editorial", t["typography"]["optional_display_font"]),
    ):
        pdfmetrics.registerFont(TTFont(name, str(fonts / (filename + ".ttf"))))
    c = canvas.Canvas(str(out), pagesize=A4, invariant=1)
    c.setTitle("Depot exchange reservations | Operating review")
    w, h = A4
    m = t["spacing"]["report_margin_pt"]
    right = w - m
    color = {k: HexColor(v) for k, v in t["colors"].items()}

    def text(x, y, value, size=12, face="Body", ink="body", align="left"):
        c.setFillColor(color[ink])
        c.setFont(face, size)
        method = {
            "left": c.drawString,
            "right": c.drawRightString,
            "center": c.drawCentredString,
        }[align]
        method(x, h - y, value)

    def para(y, value, size=12, face="Body", leading=18, width=None, ink="body"):
        for line in simpleSplit(value, face, size, width or right - m):
            text(m, y, line, size, face, ink)
            y += leading
        return y

    def rule(y, ink="grid", thick=1):
        c.setStrokeColor(color[ink])
        c.setLineWidth(thick)
        c.line(m, h - y, right, h - y)

    def frame(page, label):
        rule(42, "focus", 3)
        text(m, 65, "Depot exchange reservations", 10, "Bold", "title")
        text(right, 65, label, 10, "Body", "comparison", "right")
        rule(h - 48)
        text(
            m,
            h - 31,
            "Synthetic operating review  ·  Executive Presentation Intelligence",
            9,
            ink="comparison",
        )
        text(right, h - 31, str(page), 9, ink="comparison", align="right")

    def subsection(y, label, prose):
        text(m, y, label, 15, "Bold", "title")
        return para(y + 23, prose)

    q, v, n = b["q"], b["v"], b["nums"]
    frame(1, "Decision and evidence")
    y = para(125, q["decision"], 32, "Editorial", 37, ink="title")
    y = para(y + 10, q["authority"] + " " + q["gate"], 14, leading=21)
    rule(y + 10)
    y += 45
    text(m, y, "Completed exchanges per assigned user", 19, "Editorial", "title")
    y += 38
    text(m, y, v["effect"], 25, "Bold", "title")
    text(m + 125, y, "Self-service minus staffed booking", 12)
    lo, hi = b["scale"]

    def pos(value):
        return m + 24 + (right - m - 48) * (value - lo) / (hi - lo)

    line_y = y + 57

    def segment(x1, y1, x2, y2, ink, thick):
        c.setStrokeColor(color[ink])
        c.setLineWidth(thick)
        c.line(x1, h - y1, x2, h - y2)

    segment(pos(0), line_y - 12, pos(0), line_y + 22, "zero", 1.2)
    segment(
        pos(n["threshold"]),
        line_y + 4,
        pos(n["threshold"]),
        line_y + 15,
        "threshold",
        2,
    )
    segment(pos(n["lower"]), line_y, pos(n["upper"]), line_y, "interval", 2.5)
    for k in ("lower", "upper"):
        x = pos(n[k])
        segment(x, line_y - 4, x, line_y + 4, "interval", 2)
        text(x, line_y - 16, v[k], 10, "Bold", "focus", "center")
    c.setFillColor(color["estimate"])
    c.circle(pos(n["effect"]), h - line_y, 4, fill=1, stroke=0)
    text(pos(0) - 3, line_y + 36, "Zero", 9, ink="comparison", align="right")
    text(
        pos(n["threshold"]),
        line_y + 49,
        "Threshold",
        9,
        ink="threshold_label",
        align="center",
    )
    y = para(line_y + 81, b["interval"] + " " + b["conclusion"])
    text(
        m,
        y + 2,
        "Source  R2 · Fixed assignment ledger and analysis charter",
        9,
        ink="comparison",
    )
    y += 47
    y = subsection(y, "What the result leaves open", q["risk"] + " " + q["alternative"])
    text(
        m,
        y + 2,
        "Source  R1, R4 · Authority and inventory exposure",
        9,
        ink="comparison",
    )
    y = subsection(y + 45, "Statistical method", b["method"] + " " + b["design"])
    if y > h - 56:
        raise ValueError("method section overflows page")
    c.showPage()
    frame(2, "Financial scenarios")
    y = para(
        125,
        "Monthly contribution under inventory loss",
        31,
        "Editorial",
        36,
        ink="title",
    )
    y = para(y + 10, b["units"] + ".", 13, leading=20)
    y = para(
        y + 12,
        "Each cell gives the incremental monthly contribution relative to staffed booking. The negative-lift sensitivity is separate from the observed trial difference.",
    )
    y += 20
    box = (right - m) / 4
    for ri, row in enumerate(rows):
        if ri == 0:
            c.setFillColor(color["surface"])
            c.rect(m, h - y - 37, right - m, 37, stroke=0, fill=1)
        for j, val in enumerate(row):
            text(
                m + 8 if j == 0 else m + box * (j + 1) - 8,
                y + 24,
                val.replace("Change in completion", "Completion change"),
                10 if ri == 0 else 13,
                "Bold" if ri == 0 or j == 0 else "Body",
                "title",
                "left" if j == 0 else "right",
            )
        y += 38
        rule(y)
    y = para(y + 31, q["scenario"])
    text(m, y + 2, "Source  R3 · Monthly financial sensitivities", 9, ink="comparison")
    y = subsection(
        y + 33,
        "How to reproduce a cell",
        "Multiply eligible monthly users by the change in completion (in proportions) and contribution per additional completed exchange. Subtract the fixed expense and the selected inventory loss.",
    )
    y = subsection(y + 12, "Before another live test", q["gate"] + " " + q["authority"])
    y += 16
    text(m, y, "Source register", 15, "Bold", "title")
    for i, label in enumerate(
        (
            "R1  Decision authority",
            "R2  Assignment and estimand",
            "R3  Monthly financial sensitivities",
            "R4  Inventory and next decision",
        )
    ):
        text(m + (i % 2) * (right - m) / 2, y + 20 + 17 * (i // 2), label, 10)
    y += 38
    if y > h - 56:
        raise ValueError(f"financial section overflows page at {y}")
    c.showPage()
    c.save()
