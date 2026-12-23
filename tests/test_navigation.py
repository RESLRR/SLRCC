"""Regressions for the offline atlas, its input checks and the script boundary."""

import base64
import hashlib
import json
import sys
import unittest
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIXED = ROOT / "examples" / "mixed"
sys.path.insert(0, str(ROOT / "slr-paperreaing-pro" / "scripts"))

from navigation import Atlas, runtime, table_code  # noqa: E402
from panels import reviewed_images  # noqa: E402
from reader import Integrity, prepare  # noqa: E402
from render import count_items, render_html  # noqa: E402
from validation import Invalid, read_json, validate  # noqa: E402


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.doc = read_json(MIXED / "reading.json")
        self.audit = read_json(MIXED / "audit.json")
        self.main, self.supp = self.doc["figures"]

    def atlas(self):
        index = validate(self.doc, self.audit)
        return Atlas(self.doc, index, self.doc["evidence"], [])

    def test_bidirectional_links_require_explicit_review(self):
        atlas = self.atlas()
        self.assertIn('href="#item-S1"', atlas.route("F1"))
        self.assertIn('href="#item-F1"', atlas.jumpbar("S1A"))
        del self.audit["figure_links"]
        with self.assertRaisesRegex(Invalid, "figure_links"):
            self.atlas()
        del self.supp["related_main"]
        self.assertNotIn('href="#item-F1"', self.atlas().jumpbar("S1A"))

    def test_invalid_related_main(self):
        for ids in (["S1"], ["F1", "F1"], ["unknown"]):
            self.supp["related_main"] = self.audit["figure_links"]["S1"] = ids
            with self.subTest(ids=ids), self.assertRaisesRegex(Invalid, "关联主图"):
                self.atlas()

    def test_shared_regions_need_review_and_disjoint_boxes(self):
        zone = {"panel": "F1A", "shared": "key", "box": [25, 1260, 250, 1350]}
        self.main["navigation_regions"] = [zone]
        with self.assertRaisesRegex(Invalid, "navigation_regions"):
            self.atlas()
        self.audit["navigation_regions"] = {"F1": [zone.copy()]}
        self.assertIn('class="zone extra-piece" href="#item-F1A"', self.atlas().hotspots("F1"))
        for zones, message in (
            ([zone, dict(zone, panel="F1B")], "重叠"),
            ([dict(zone, box=[25, 100, 250, 1350])], "超出"),
            ([dict(zone, panel="S1A")], "已登记"),
        ):
            self.main["navigation_regions"] = self.audit["navigation_regions"]["F1"] = zones
            with self.subTest(zones=zones), self.assertRaisesRegex(Invalid, message):
                self.atlas()

    def test_missing_crop_with_valid_shared_region_gives_validation_error(self):
        zones = [{"panel": "F1A", "shared": "key", "box": [25, 1260, 250, 1350]}]
        self.main["navigation_regions"] = zones
        self.audit["navigation_regions"] = {"F1": zones}
        del self.doc["evidence"][1]["crop"]
        with self.assertRaisesRegex(Invalid, "crop"):
            validate(self.doc, self.audit)
            reviewed_images(self.doc, MIXED, self.audit["crops"])

    def test_nested_panel_is_not_a_range(self):
        self.doc["evidence"][0]["label"] = self.audit["figures"]["F1"][0] = "A-1"
        self.assertEqual(self.atlas().panels["F1A"]["label"], "A-1")
        self.doc["evidence"][0]["label"] = "A-1/A-2"
        with self.assertRaisesRegex(Invalid, "合并"):
            self.atlas()

    def test_table_uses_printed_number_even_with_descriptive_id(self):
        for label in ("Table S6 · Population", "Supplementary Table 6", "补充表 6"):
            with self.subTest(label=label):
                self.assertEqual(table_code(dict(id="Population", label=label, supplement=True)), "S6")

    def test_graphical_abstract_has_separate_counts(self):
        self.doc["figures"].append(dict(id="Overview", supplement=False, graphical_abstract=True))
        self.doc["evidence"].append(dict(kind="panel", figure="Overview"))
        counts = count_items(self.doc)
        self.assertEqual((counts["主图"], counts["主图分图"]), (1, 4))
        self.assertEqual((counts["图形摘要"], counts["图形摘要分图"]), (1, 1))
        self.assertEqual((counts["补充图"], counts["补充图分图"]), (1, 1))

    def test_title_round_trips_as_text_and_only_packaged_script_can_execute(self):
        title = 'A & B "</div><script>test()</script>'
        self.main["label"] = "图 1 · " + title
        images = reviewed_images(self.doc, MIXED, self.audit["crops"])
        page = render_html(self.doc, self.audit, validate(self.doc, self.audit), images)
        data = page.split('<div id="reader-data" hidden>', 1)[1].split("</div>", 1)[0]
        self.assertEqual(json.loads(unescape(data))["figures"]["F1"]["title"], title)
        script = runtime()
        digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
        self.assertIn(f"script-src 'sha256-{digest}';", page)
        check = Integrity(script)
        check.feed(page)
        check.close()
        for old, new in ((digest, "wrong"), (script, "test()"), ("<body ", '<body onload="test()" ')):
            with self.subTest(change=new), self.assertRaises(Invalid):
                check = Integrity(script)
                check.feed(page.replace(old, new, 1))
                check.close()

    def test_table_only_report_stays_static(self):
        fixture = ROOT / "examples" / "selection"
        page = prepare(fixture / "reading.json", fixture / "audit.json")["report.html"]
        self.assertNotIn("<script", page)
        self.assertIn('href="#item-T1"', page)
