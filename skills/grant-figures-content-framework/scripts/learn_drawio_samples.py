#!/usr/bin/env python3
"""Learn local grant-figure style patterns from editable draw.io samples."""

from __future__ import annotations

import argparse
import base64
import html
import re
import statistics
import sys
import urllib.parse
import xml.etree.ElementTree as ET
import zlib
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
SKILLS_DIR = SKILL_DIR.parent
SHARED_DIR = SKILLS_DIR / "_shared"
DEFAULT_RAW_DIR = SHARED_DIR / "learning" / "raw"
DEFAULT_OUTPUT = SHARED_DIR / "learning" / "derived" / "style-memory.md"


@dataclass
class CellInfo:
    value: str
    style: dict[str, str | bool]
    x: float
    y: float
    width: float
    height: float


@dataclass
class SampleInfo:
    path: Path
    diagram_name: str
    page_index: int
    page_width: int | None
    page_height: int | None
    vertices: list[CellInfo]
    edge_count: int


def parse_style(style_text: str) -> dict[str, str | bool]:
    result: dict[str, str | bool] = {}
    for part in style_text.split(";"):
        if not part:
            continue
        if "=" in part:
            key, value = part.split("=", 1)
            result[key] = value
        else:
            result[part] = True
    return result


def clean_value(value: str) -> str:
    value = html.unescape(value or "")
    value = re.sub(r"<br\s*/?>", " | ", value, flags=re.IGNORECASE)
    value = re.sub(r"<[^>]+>", "", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def model_from_diagram(diagram: ET.Element, path: Path) -> ET.Element:
    model = diagram.find("mxGraphModel")
    if model is None:
        if not diagram.text or not diagram.text.strip():
            raise ValueError(f"No mxGraphModel or compressed payload found: {path}")
        payload = base64.b64decode(diagram.text.strip())
        inflated = zlib.decompress(payload, -15).decode("utf-8")
        model = ET.fromstring(urllib.parse.unquote(inflated))
    return model


def sample_from_diagram(path: Path, diagram: ET.Element, page_index: int) -> SampleInfo:
    model = model_from_diagram(diagram, path)
    page_width = int(float(model.attrib["pageWidth"])) if "pageWidth" in model.attrib else None
    page_height = int(float(model.attrib["pageHeight"])) if "pageHeight" in model.attrib else None
    vertices: list[CellInfo] = []
    edge_count = 0

    for cell in model.findall(".//mxCell"):
        if cell.attrib.get("edge") == "1":
            edge_count += 1
            continue
        if cell.attrib.get("vertex") != "1":
            continue
        geometry = cell.find("mxGeometry")
        if geometry is None:
            continue
        vertices.append(
            CellInfo(
                value=clean_value(cell.attrib.get("value", "")),
                style=parse_style(cell.attrib.get("style", "")),
                x=float(geometry.attrib.get("x", 0)),
                y=float(geometry.attrib.get("y", 0)),
                width=float(geometry.attrib.get("width", 0)),
                height=float(geometry.attrib.get("height", 0)),
            )
        )

    return SampleInfo(
        path=path,
        diagram_name=diagram.attrib.get("name", path.stem),
        page_index=page_index,
        page_width=page_width,
        page_height=page_height,
        vertices=vertices,
        edge_count=edge_count,
    )


def read_samples(path: Path) -> list[SampleInfo]:
    root = ET.parse(path).getroot()
    diagrams = root.findall("diagram")
    if not diagrams:
        raise ValueError(f"No <diagram> found: {path}")
    return [sample_from_diagram(path, diagram, index) for index, diagram in enumerate(diagrams, start=1)]


def classify_sample(sample: SampleInfo) -> str:
    text = " ".join([sample.path.name, sample.diagram_name] + [cell.value for cell in sample.vertices])
    if any(term in text for term in ["技术路线", "technical", "roadmap", "方法支撑"]):
        return "technical-route-style"
    if any(term in text for term in ["内容框架", "content-framework", "研究内容", "核心问题"]):
        return "content-framework"
    return "grant-figure"


def counter_for(samples: list[SampleInfo], key: str) -> Counter[str]:
    counter: Counter[str] = Counter()
    for sample in samples:
        for cell in sample.vertices:
            value = cell.style.get(key)
            if isinstance(value, str) and value:
                counter[value] += 1
    return counter


def numeric_style_values(samples: list[SampleInfo], key: str) -> list[float]:
    values: list[float] = []
    for sample in samples:
        for cell in sample.vertices:
            raw = cell.style.get(key)
            if isinstance(raw, str):
                try:
                    values.append(float(raw))
                except ValueError:
                    pass
    return values


def common_labels(sample: SampleInfo, limit: int = 18) -> list[str]:
    labels = [cell.value for cell in sample.vertices if cell.value]
    labels.sort(key=lambda text: (len(text), text))
    return labels[:limit]


def infer_patterns(sample: SampleInfo, sample_type: str) -> list[str]:
    text = " ".join(cell.value for cell in sample.vertices)
    patterns: list[str] = []
    dashed = sum(1 for cell in sample.vertices if cell.style.get("dashed") == "1")
    if dashed:
        patterns.append(f"Use dashed containers for major zones ({dashed} observed).")
    if sample_type == "technical-route-style":
        if "研究层次" in text:
            patterns.append("Visual-only: reuse the left-side hierarchy axis placement and spacing.")
        if "研究逻辑" in text or "方法支撑" in text:
            patterns.append("Visual-only: reuse the right-side auxiliary axis placement; do not reuse method or process labels.")
        if "最终研究产出" in text or "研究贡献" in text:
            patterns.append("Visual-only: reuse the bottom output band and small sub-box rhythm.")
        if not patterns:
            patterns.append("Visual-only: preserve grid discipline, typography, and restrained black-and-white grouping.")
        return patterns

    if all(term in text for term in ["核心问题", "分析维度", "主要内容", "预期贡献"]):
        patterns.append("Use a module matrix with rows for core question, dimension, content, and contribution.")
    if "研究层次" in text:
        patterns.append("Use a left-side research hierarchy axis when the figure is dense.")
    if "研究逻辑" in text or "方法支撑" in text:
        patterns.append("Use a right-side logic/support axis to explain how the center should be read.")
    if "最终研究产出" in text or "研究贡献" in text:
        patterns.append("Use a bottom output/contribution band with small sub-boxes.")
    if not patterns:
        patterns.append("Preserve the sample's grid discipline and restrained black-and-white style.")
    return patterns


def summarize(samples: list[SampleInfo]) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    font_families = counter_for(samples, "fontFamily")
    fill_colors = counter_for(samples, "fillColor")
    stroke_colors = counter_for(samples, "strokeColor")
    font_sizes = numeric_style_values(samples, "fontSize")
    stroke_widths = numeric_style_values(samples, "strokeWidth")

    pages = Counter(
        f"{sample.page_width} x {sample.page_height}"
        for sample in samples
        if sample.page_width and sample.page_height
    )

    lines: list[str] = [
        "# Local Grant Figure Style Memory",
        "",
        f"Generated: {now}",
        "",
        "This file is local and intentionally ignored by Git. It may contain private proposal-derived labels.",
        "",
        "## How To Use",
        "",
        "- Treat this as the user's local taste memory for Chinese grant figures.",
        "- Use it to adapt layout grammar, density, fonts, strokes, fills, and grouping.",
        "- Do not copy private sample wording into a new figure unless the current proposal text supports it.",
        "- Technical-route samples may inform visual style, but they do not enable technical-route drawing in the content-framework skill.",
        "- For technical-route samples, learn visual layout only; ignore their method, process, and stage labels.",
        "",
        "## Aggregate Visual Defaults",
        "",
    ]

    if pages:
        lines.append("- Common canvas sizes: " + ", ".join(f"{k} ({v})" for k, v in pages.most_common(5)) + ".")
    if font_families:
        lines.append("- Common fonts: " + ", ".join(f"{k} ({v})" for k, v in font_families.most_common(5)) + ".")
    if font_sizes:
        lines.append(f"- Font size range: {min(font_sizes):g}-{max(font_sizes):g}; median {statistics.median(font_sizes):g}.")
    if stroke_colors:
        lines.append("- Common stroke colors: " + ", ".join(f"{k} ({v})" for k, v in stroke_colors.most_common(5)) + ".")
    if fill_colors:
        lines.append("- Common fills: " + ", ".join(f"{k} ({v})" for k, v in fill_colors.most_common(6)) + ".")
    if stroke_widths:
        lines.append(f"- Stroke width range: {min(stroke_widths):g}-{max(stroke_widths):g}; median {statistics.median(stroke_widths):g}.")

    lines.extend(
        [
            "",
            "## Learned Design Tendencies",
            "",
            "- Prefer strict black-and-white academic diagrams over colorful infographics.",
            "- Prefer SimSun/Song-style Chinese typography when the figure should feel like a grant application page.",
            "- Use light gray title/summary bands, white content cells, black borders, and dashed section containers.",
            "- For dense content-framework figures, prefer a side-axis plus central matrix instead of oversized cards.",
            "- Keep row labels parallel and make the bottom contribution/output layer explicit.",
            "",
            "## Samples",
            "",
        ]
    )

    for sample in samples:
        sample_type = classify_sample(sample)
        dashed = sum(1 for cell in sample.vertices if cell.style.get("dashed") == "1")
        heading = sample.path.name
        if sample.page_index > 1 or sum(1 for item in samples if item.path == sample.path) > 1:
            heading = f"{sample.path.name} / page {sample.page_index}"
        lines.extend(
            [
                f"### {heading}",
                "",
                f"- Diagram name: {sample.diagram_name}",
                f"- Type: {sample_type}",
                f"- Canvas: {sample.page_width} x {sample.page_height}",
                f"- Editable boxes: {len(sample.vertices)}; connectors: {sample.edge_count}; dashed containers: {dashed}",
                "- Visual-only reusable patterns:" if sample_type == "technical-route-style" else "- Reusable patterns:",
            ]
        )
        for pattern in infer_patterns(sample, sample_type):
            lines.append(f"  - {pattern}")
        labels = [] if sample_type == "technical-route-style" else common_labels(sample)
        if labels:
            lines.append("- Short label anchors:")
            for label in labels[:12]:
                lines.append(f"  - {label}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def collect_paths(args: argparse.Namespace) -> list[Path]:
    paths = [Path(item).expanduser().resolve() for item in args.samples]
    if not paths:
        raw_dir = Path(args.raw_dir).expanduser().resolve()
        paths = sorted(raw_dir.glob("*.drawio"))
    return paths


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("samples", nargs="*", help="Optional .drawio files. Defaults to raw dir.")
    parser.add_argument("--raw-dir", default=str(DEFAULT_RAW_DIR), help="Directory to scan when samples are omitted.")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Markdown style-memory output path.")
    parser.add_argument("--strict", action="store_true", help="Stop on the first unreadable sample instead of skipping it.")
    args = parser.parse_args()

    paths = collect_paths(args)
    if not paths:
        raise SystemExit(f"No .drawio samples found. Put raw files in: {Path(args.raw_dir).expanduser().resolve()}")

    samples: list[SampleInfo] = []
    errors: list[str] = []
    for path in paths:
        if path.suffix.lower() != ".drawio":
            continue
        try:
            samples.extend(read_samples(path))
        except Exception as exc:
            message = f"ERROR {path}: {exc}"
            if args.strict:
                raise SystemExit(message) from exc
            errors.append(message)
            print(message, file=sys.stderr)

    if not samples:
        raise SystemExit("No readable .drawio samples were provided.")

    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(summarize(samples), encoding="utf-8")
    print(f"Wrote style memory: {output}")
    print(f"Samples learned: {len(samples)}")
    if errors:
        print(f"Skipped unreadable samples: {len(errors)}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
