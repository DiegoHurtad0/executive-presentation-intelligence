"""Inspect internal chart and spreadsheet relationships in locally authored test packages."""

from pathlib import PurePosixPath
from posixpath import normpath
from xml.etree import ElementTree as ET
from zipfile import ZipFile

C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P = "{http://schemas.openxmlformats.org/package/2006/relationships}"
TYPES = R[1:-1] + "/"


def check_relationships(path, require_workbook=True):
    with ZipFile(path) as package:
        members = set(package.namelist())

        def resolve(part, element, kind):
            location = PurePosixPath(part)
            rels = str(location.parent / "_rels" / (location.name + ".rels"))
            rid = element.get(R + "id")
            if not rid or rels not in members:
                raise ValueError(f"{part}: missing {kind} relationship")
            matches = [
                r
                for r in ET.fromstring(package.read(rels)).findall(P + "Relationship")
                if r.get("Id") == rid
            ]
            if len(matches) != 1 or matches[0].get("Type") != TYPES + kind:
                raise ValueError(f"{part}: broken {kind} relationship {rid}")
            rel = matches[0]
            if rel.get("TargetMode", "Internal") != "Internal":
                raise ValueError(f"{part}: external {kind} target")
            target = normpath(str(location.parent / rel.get("Target", ""))).lstrip("/")
            if target not in members:
                raise ValueError(f"{part}: missing {kind} target {target}")
            return target

        for slide in sorted(
            m
            for m in members
            if m.startswith("ppt/slides/slide") and m.endswith(".xml")
        ):
            for node in ET.fromstring(package.read(slide)).iter(C + "chart"):
                chart = resolve(slide, node, "chart")
                root = ET.fromstring(package.read(chart))
                if root.tag != C + "chartSpace":
                    raise ValueError(f"{slide}: target is not a chart part")
                external = root.findall(C + "externalData")
                if not external and not require_workbook:
                    continue
                if len(external) != 1:
                    raise ValueError(f"{chart}: missing or ambiguous embedded workbook")
                workbook = resolve(chart, external[0], "package")
                if not workbook.lower().endswith(".xlsx"):
                    raise ValueError(f"{chart}: expected embedded XLSX target")
