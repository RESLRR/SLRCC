"""Offline report regressions. No browser or network required."""
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
MIXED = ROOT / "examples" / "mixed"
SELECTION = ROOT / "examples" / "selection"
sys.path.insert(0, str(ROOT / "slr-paperreaing-pro" / "scripts"))

from panels import reviewed_images  # noqa: E402
from reader import prepare  # noqa: E402
from render import render_html, render_ledger  # noqa: E402
from validation import read_json, validate  # noqa: E402


def article(html, key):
    return html.split(f'id="{key}"', 1)[1].split("</article>", 1)[0]


class ReportProTests(unittest.TestCase):
    def test_fixed_scheme_a(self):
        html = prepare(MIXED / "reading.json", MIXED / "audit.json")["report.html"]
        expected = {"paper": "#FFFFFF", "ink": "#263849", "navy": "#183653", "sub": "#54677A",
                    "accent": "#006C66", "mint": "#EEF8F6", "amber": "#8B540F", "sand": "#FFF7E8",
                    "red": "#A0313E", "rose": "#FFF1F3", "line": "#D9E2E9", "wash": "#F2F6F9"}
        css = html.split("<style>", 1)[1].split("</style>", 1)[0]
        for key, value in expected.items():
            self.assertEqual(re.findall(rf"--{key}\s*:\s*([^;}}]+)", css), [value])

    def test_panel_preserves_conflict_outside_collapsed_steps(self):
        doc, audit = (read_json(MIXED / name) for name in ("reading.json", "audit.json"))
        item = next(e for e in doc["evidence"] if e["id"] == "F1C")
        item["conflict"] = "图 1C 圆点偏离标注的 −0.30，需核对原始估计。"
        self.assertIn("F1C", audit["conflicts"])
        images = reviewed_images(doc, MIXED, audit["crops"])
        panel = article(render_html(doc, audit, validate(doc, audit), images), "item-F1C")
        self.assertIn(item["conflict"], panel.split("</ol>", 1)[1].split('<div class="context">', 1)[0])
        self.assertIn(item["conflict"], render_ledger(doc, audit))

    def test_selection_trace_and_mechanism_links(self):
        files = prepare(SELECTION / "reading.json", SELECTION / "audit.json")
        html, ledger = files["report.html"], files["ledger.md"]
        doc = read_json(SELECTION / "reading.json")
        self.assertNotIn("<input ", html)
        self.assertNotIn('data-panel-image=', html)
        self.assertIn('href="#selection-T1"', html)
        source = article(html, "item-T1")
        trace = source.split('id="selection-T1"', 1)[1]
        self.assertIn('href="#item-E1"', trace)
        for name in ("A", "B", "C"):
            self.assertEqual(trace.count(f"<h5>{name}</h5>"), 1)
            self.assertIn(f"| {name} |", ledger)
        for body in (trace, ledger):
            self.assertEqual(body.count("未列后续证据"), 2)
        for body in (source, ledger):
            self.assertIn(doc["evidence"][0]["conflict"], body)
        for i, (status, label) in enumerate((("supported", "支持"), ("unresolved", "尚不能区分")), 1):
            claim = article(html, f"claim-{i}")
            self.assertIn(f'data-status="{status}"', claim)
            self.assertIn(f"<strong>{label}</strong>", claim)
            self.assertIn(f"| {label} | T1、E1 |", ledger)
            for key in ("T1", "E1"):
                self.assertIn(f'href="#item-{key}"', claim)
                self.assertIn(f'href="#claim-{i}"', article(html, f"item-{key}"))

    def test_analysis_text_is_escaped_in_both_outputs(self):
        doc, audit = (read_json(SELECTION / name) for name in ("reading.json", "audit.json"))
        for row, field in ((doc["review"]["selections"][0]["candidates"][1], "decision"),
                           (doc["review"]["mechanisms"][0], "model"), (doc["evidence"][0], "conflict")):
            row[field] = "文字 <em>例</em> | A & B"
        html = render_html(doc, audit, validate(doc, audit), {})
        ledger = render_ledger(doc, audit)
        for body in (html, ledger):
            self.assertNotIn("<em>例</em>", body)
            self.assertEqual(body.count("&lt;em&gt;例&lt;/em&gt;"), 3)
        self.assertIn(r"\| A &amp; B", ledger)

    def test_depths_with_independent_panel_expansion(self):
        files = prepare(MIXED / "reading.json", MIXED / "audit.json")
        html, ledger = files["report.html"], files["ledger.md"]
        self.assertEqual(re.findall(r'name="depth" id="depth-(\w+)"( checked)?',html),
                         [("quick",""), ("standard"," checked"), ("full","")])
        css=html.split("<style>",1)[1].split("</style>",1)[0]
        screen=css.split("@media print",1)[0]
        self.assertIn(".local:not(:checked)~.steps li:not(.q6,.q7,.q8)",screen)
        self.assertIn("li:not(.q7)",screen)
        self.assertNotRegex(html,r'<input type="checkbox"[^>]*\bchecked\b')
        for key in ("F1A", "F1B", "F1C", "F1D", "S1A"):
            panel = article(html, "item-" + key)
            self.assertEqual(html.count(f'data-panel-image="{key}"'), 1)
            self.assertRegex(panel, f'<summary[^>]*><img data-panel-image="{key}"')
            self.assertLess(panel.index("data-panel-image="), panel.index(f'id="expand-{key}"'))
            self.assertEqual(panel.count('<input type="checkbox" class="local"'), 1)
            self.assertIn(f'for="expand-{key}"', panel)
            self.assertEqual(panel.count('<ol class="steps">'), 1)
            self.assertEqual(re.findall(r'<li class="q(\d)" value="\1">', panel), list("123456789"))
            block = ledger.split(f"### {key} · ", 1)[1].split("\n##", 1)[0]
            self.assertEqual(re.findall(r"^(\d)\. \*\*", block, re.M), list("123456789"))

    def test_layout_changes_do_not_require_recutting(self):
        doc, audit = (read_json(MIXED / name) for name in ("reading.json", "audit.json"))
        items = {e["id"]: e for e in doc["evidence"]}
        items["F1A"]["layout"] = items["F1C"]["layout"] = "auto"
        items["F1D"]["layout"] = "wide"
        images = reviewed_images(doc, MIXED, audit["crops"])
        html = render_html(doc, audit, validate(doc, audit), images)
        for key, layout in (("F1A", "wide"), ("F1C", "split"), ("F1D", "wide"), ("T1", "text")):
            self.assertIn(f'data-layout="{layout}"', article(html, "item-" + key))


if __name__ == "__main__":
    unittest.main()
