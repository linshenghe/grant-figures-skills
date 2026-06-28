import base64
import subprocess
import sys
import tempfile
import unittest
import urllib.parse
import zlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/grant-figures-content-framework/scripts/learn_drawio_samples.py"


def plain_drawio(diagrams):
    pages = []
    for index, (name, body) in enumerate(diagrams, start=1):
        pages.append(f'<diagram id="page-{index}" name="{name}">{body}</diagram>')
    return "<mxfile>" + "".join(pages) + "</mxfile>\n"


def model(cells):
    return (
        '<mxGraphModel pageWidth="800" pageHeight="500"><root>'
        '<mxCell id="0"/><mxCell id="1" parent="0"/>'
        + "".join(cells)
        + "</root></mxGraphModel>"
    )


def vertex(cell_id, value, style="rounded=0;whiteSpace=wrap;html=1;fontFamily=SimSun;fontSize=13;strokeColor=#000000;fillColor=#ffffff;strokeWidth=1;"):
    return (
        f'<mxCell id="{cell_id}" value="{value}" style="{style}" vertex="1" parent="1">'
        '<mxGeometry x="10" y="10" width="160" height="60" as="geometry"/>'
        "</mxCell>"
    )


def compressed_model(xml):
    encoded = urllib.parse.quote(xml).encode()
    compressor = zlib.compressobj(level=9, wbits=-15)
    payload = compressor.compress(encoded) + compressor.flush()
    return base64.b64encode(payload).decode()


def run_script(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


class LearnDrawioSamplesTests(unittest.TestCase):
    def test_technical_route_samples_do_not_emit_semantic_anchors(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sample = tmp_path / "technical.drawio"
            output = tmp_path / "style.md"
            body = model(
                [
                    vertex("a", "研究思路与技术路线"),
                    vertex("b", "方法支撑"),
                    vertex("c", "问卷调查 | 结构方程模型"),
                ]
            )
            sample.write_text(plain_drawio([("图2 技术路线图", body)]), encoding="utf-8")

            result = run_script(sample, "--output", output)

            self.assertEqual(result.returncode, 0, result.stderr)
            text = output.read_text(encoding="utf-8")
            self.assertIn("Type: technical-route-style", text)
            self.assertIn("Visual-only reusable patterns:", text)
            self.assertNotIn("Short label anchors:", text)
            self.assertNotIn("问卷调查", text)
            self.assertNotIn("结构方程模型", text)

    def test_reads_all_pages_and_compressed_diagrams(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            sample = tmp_path / "multi.drawio"
            output = tmp_path / "style.md"
            first = model([vertex("a", "第一页内容框架 | 核心问题 | 分析维度 | 主要内容 | 预期贡献")])
            second = compressed_model(model([vertex("b", "第二页内容框架 | 研究贡献")]))
            sample.write_text(
                plain_drawio(
                    [
                        ("第一页", first),
                        ("第二页", second),
                    ]
                ),
                encoding="utf-8",
            )

            result = run_script(sample, "--output", output)

            self.assertEqual(result.returncode, 0, result.stderr)
            text = output.read_text(encoding="utf-8")
            self.assertIn("Diagram name: 第一页", text)
            self.assertIn("Diagram name: 第二页", text)
            self.assertIn("Samples learned: 2", result.stdout)

    def test_bad_sample_is_reported_without_blocking_valid_samples(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            good = tmp_path / "good.drawio"
            bad = tmp_path / "bad.drawio"
            output = tmp_path / "style.md"
            good.write_text(plain_drawio([("good", model([vertex("a", "内容框架 | 核心问题")]))]), encoding="utf-8")
            bad.write_text("<mxfile><diagram></diagram></mxfile>", encoding="utf-8")

            result = run_script(good, bad, "--output", output)

            self.assertEqual(result.returncode, 0)
            self.assertTrue(output.exists())
            self.assertIn("ERROR", result.stderr)
            self.assertIn("bad.drawio", result.stderr)
            self.assertIn("Skipped unreadable samples: 1", result.stderr)


if __name__ == "__main__":
    unittest.main()
