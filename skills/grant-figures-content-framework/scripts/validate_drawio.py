#!/usr/bin/env python3
"""Validate grant-figure draw.io source and optional SVG/PNG exports."""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def parse_xml(path: Path) -> ET.Element:
    if not path.exists():
        raise ValueError(f"File not found: {path}")
    if path.stat().st_size == 0:
        raise ValueError(f"File is empty: {path}")
    try:
        return ET.parse(path).getroot()
    except ET.ParseError as exc:
        raise ValueError(f"XML parse failed for {path}: {exc}") from exc


def validate_drawio(path: Path) -> list[str]:
    root = parse_xml(path)
    if root.tag != "mxfile":
        raise ValueError(f"Expected root <mxfile>, got <{root.tag}> in {path}")

    diagrams = root.findall("diagram")
    if not diagrams:
        raise ValueError(f"No <diagram> pages found in {path}")

    warnings: list[str] = []
    xml_text = path.read_text(encoding="utf-8")
    if "<mxCell" not in xml_text:
        raise ValueError(f"No mxCell elements found in {path}")

    vertex_count = xml_text.count('vertex="1"')
    edge_count = xml_text.count('edge="1"')
    if vertex_count < 6:
        warnings.append(f"Only {vertex_count} editable vertex cells found; expected a real framework diagram.")
    if edge_count < 3:
        warnings.append(f"Only {edge_count} connector cells found; check whether module relations are explicit.")

    banned_terms = ["第一阶段", "第二阶段", "年度计划", "问卷调查", "SEM", "扎根理论"]
    found = [term for term in banned_terms if term in xml_text]
    if found:
        warnings.append("Possible technical-route or method-process terms found: " + ", ".join(found))

    return warnings


def validate_svg(path: Path) -> None:
    root = parse_xml(path)
    tag = root.tag.split("}", 1)[-1]
    if tag != "svg":
        raise ValueError(f"Expected SVG root, got <{root.tag}> in {path}")


def validate_png(path: Path) -> None:
    if not path.exists():
        raise ValueError(f"File not found: {path}")
    if path.stat().st_size == 0:
        raise ValueError(f"File is empty: {path}")
    with path.open("rb") as handle:
        signature = handle.read(8)
    if signature != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"PNG signature check failed for {path}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drawio", type=Path, help="Path to .drawio source")
    parser.add_argument("--svg", type=Path, help="Optional exported SVG path")
    parser.add_argument("--png", type=Path, help="Optional exported PNG path")
    args = parser.parse_args(argv)

    try:
        warnings = validate_drawio(args.drawio)
        if args.svg:
            validate_svg(args.svg)
        if args.png:
            validate_png(args.png)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    for warning in warnings:
        print(f"WARNING: {warning}")
    print("OK: draw.io source and requested exports validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
