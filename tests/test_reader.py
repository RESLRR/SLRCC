"""Run with python -m unittest discover -s tests -v from the repository root."""
import base64
import io
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "mixed"
SCRIPTS = ROOT / "slr-paperreaing-pro" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from panels import reviewed_images  # noqa: E402
from reader import prepare, publish, verify  # noqa: E402
from render import count_items, render_html, render_ledger  # noqa: E402
from validation import Invalid, read_json, validate  # noqa: E402


def theory():
    """No figures, clinical fields, sequencing or experimental method required."""
    d = dict(schema_version=3, paper_id="logic", mode="demo", title="反例与边界", citation="虚构短文",
             sources=[dict(id="P", label="短文", state="read", scope="完整论证")],
             questions=[dict(id="Q1", role="main", origin="explicit", ask="间隔允许为零时，序列仍严格递增吗？",
                             known="原命题假设间隔为正。", gap="零间隔是否影响严格性？",
                             distinguish="允许重复就可能构造反例。",
                             anchors=[dict(kind="aim", format="paraphrase", at="P#第一段", text="考察零间隔的情形。")],
                             answerable="检验全称命题。", author="全称命题不成立。",
                             verdict="相邻两项相等便构成反例。", limit="不排除非递减。", key=["X"])],
             evidence=[dict(id="X", kind="argument", label="反例", at="P#第2段", purpose="检验严格性",
                            comparison="相等与严格增加", unit="相邻两项", readout="检查大小关系",
                            finding="两项相等", interpretation="不能总是严格增加", limit="未违背非递减性",
                            next="回到必要条件", domains={"other": "反例推翻全称命题。"}, methods=[],
                            no_method="仅作逻辑论证。", links=[dict(question="Q1", relation="challenges",
                                                              why="给出了间隔为零的反例。")])],
             figures=[], methods=[], bridges=[],
             passages=[dict(id="B", section="body", at="P#第2段", original="Take 1, 1.", zh="取 1，1。",
                            comment="两个相邻项相等。", evidence=["X"])],
             absent={k: "原文为连贯论证，无独立章节。" for k in ("abstract", "discussion", "results", "conclusion")},
             review=dict(consistency="条件一致", innovation="放宽假设", citations="原文未引文献", unresolved="其他边界"))
    a = dict(schema_version=3, paper_id="logic", reread="重看全称命题与反例。", sources={"P": "read"},
             questions={"Q1": ["P#第一段"]}, figures={}, supplement=[], evidence={"X": ["argument", "P#第2段", "other"]},
             methods={}, bridges=[], passages=dict(abstract=[], results=[], body=["B"], discussion=[], conclusion=[]),
             crops={})
    return d, a


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.doc = read_json(DEMO / "reading.json")
        self.audit = read_json(DEMO / "audit.json")
        self.q = self.doc["questions"][0]
        self.e = self.doc["evidence"]

    def validate(self):
        return validate(self.doc, self.audit)

    def images(self):
        return reviewed_images(self.doc, DEMO, self.audit["crops"])

    def test_mixed_roundtrip_and_geometry(self):
        files = prepare(DEMO / "reading.json", DEMO / "audit.json")
        html = files["report.html"]
        self.assertEqual(set(files), {"report.html", "ledger.md"})
        self.assertEqual(html.count("data-question="), 3)
        self.assertEqual(html.count("data-evidence="), 7)
        self.assertEqual(html.count("data-panel-image="), 5)
        self.assertEqual(html.count("data-shared="), 4)
        self.assertEqual(html.count("data-figure="), 2)
        self.assertEqual(html.count("data-method="), 4)
        self.assertEqual(html.count("data-passage="), 7)
        self.assertIn("−0.30", html)
        self.assertIn("−0.30", files["ledger.md"])
        self.assertIn("临床", files["ledger.md"])
        self.assertIn("生信与计算", files["ledger.md"])
        self.assertLess(html.index(self.q["ask"]), html.index("−0.30"))
        self.assertLess(html.index('id="item-R1"'), html.index('id="item-F1A"'))
        self.assertIn('href="#item-Q1"', html)
        self.assertEqual(count_items(self.doc)["补充图分图"], 1)
        for item in self.e:
            if item["kind"] != "panel":
                continue
            tag = re.search(r'data-panel-image="' + item["id"] + r'" src="data:image/png;base64,([^"]+)"', html)
            self.assertIsNotNone(tag)
            with Image.open(io.BytesIO(base64.b64decode(tag[1]))) as actual:
                fig = next(x for x in self.doc["figures"] if x["id"] == item["figure"])
                with Image.open(DEMO / fig["image"]) as source:
                    expected = source.crop(item["crop"]["box"])
                    self.assertEqual(expected.size, actual.size)
                    self.assertEqual(expected.tobytes(), actual.tobytes())

    def test_theory_without_fake_measurements(self):
        d, a = theory()
        index = validate(d, a)
        html = render_html(d, a, index, {})
        self.assertIn("相邻两项", html)
        self.assertNotIn("<img ", html)
        self.assertEqual(count_items(d)["主图"], 0)

    def test_close_reading_in_both_outputs(self):
        files = prepare(DEMO / "reading.json", DEMO / "audit.json")
        html, ledger = files["report.html"], files["ledger.md"]
        self.assertEqual(html.count('<article class="angle"'), 11)
        self.assertEqual(html.count('<ol class="steps">'), 5)
        for body in (html, ledger):
            for data in (self.doc["reader"], self.doc["review"]):
                for value in data.values():
                    if isinstance(value, str):
                        self.assertIn(value, body)
            for prompt in self.doc["review"]["discussion"]:
                self.assertIn(prompt["question"], body)
                self.assertIn(prompt["distinguish"], body)
            for item in self.e:
                if item["kind"] != "panel":
                    continue
                fields = ("purpose", "previous", "principle", "comparison", "unit", "controls",
                          "readout", "finding", "interpretation", "sufficiency", "limit", "next")
                start = body.index(f'data-evidence="{item["id"]}"' if body is html
                                   else f'### {item["id"]} · ')
                for key in fields:
                    start = body.index(item[key], start) + len(item[key])

    def test_paragraphs_drive_order_even_across_figures_and_repeated_citations(self):
        # The abstract mentions A first. The narrative starts at C, takes a detour
        # through the supplement, then returns to A. A repeat must not duplicate C.
        self.doc["passages"][1]["evidence"] = ["F1C", "S1A", "F1A", "T1"]
        self.doc["passages"][2]["evidence"] = ["F1B", "F1C", "F1D"]
        self.audit["narrative"][:2] = [["R1", ["F1C", "S1A", "F1A", "T1"]],
                                      ["R2", ["F1B", "F1C", "F1D"]]]
        html = render_html(self.doc, self.audit, self.validate(), self.images())
        ledger = render_ledger(self.doc, self.audit)
        expected = ["F1C", "S1A", "F1A", "T1", "F1B", "F1D", "E1"]
        self.assertEqual(re.findall('data-evidence="([^"]+)"', html), expected)
        reading = ledger.split("## 按作者行文精读")[1].split("## 按证据回查问题")[0]
        self.assertEqual(re.findall(r'^### (\w+) · ', reading, re.M), expected)
        self.assertEqual(html.count('data-figure="F1"'), 1)
        self.assertLess(html.index('id="item-R1"'), html.index('id="item-F1C"'))
        self.assertLess(html.index('id="item-T1"'), html.index('id="item-R2"'))
        self.assertLess(html.index('id="item-D1"'), html.index('id="item-R4"'))
        self.assertIn('href="#item-F1C"', html.split('id="item-R2"')[1].split('id="item-F1B"')[0])

    def test_caption_only_supplement_still_has_its_nine_answers(self):
        # A supplementary panel occurs only in its caption. The abstract is not an anchor.
        for p in self.doc["passages"]:
            if p["id"] == "D1":
                p["evidence"].remove("S1A")
        self.doc["passages"].pop()
        self.audit["passages"]["results"].remove("R4")
        self.audit["narrative"][3] = ["D1", ["F1B", "F1C"]]
        self.audit["narrative"][-1] = [None, ["S1A"]]
        html = render_html(self.doc, self.audit, self.validate(), self.images())
        self.assertGreater(html.index('id="item-S1A"'), html.index('id="item-C1"'))
        self.assertEqual(html.count('data-panel-image="S1A"'), 1)
        self.assertIn(self.e[4]["sufficiency"], html.split('id="item-S1A"')[1])

    def test_reordered_or_dropped_reference_fails_independent_check(self):
        for changed in (["F1B", "F1A", "T1"], ["F1A", "F1B"]):
            with self.subTest(changed=changed), self.assertRaisesRegex(Invalid, "narrative"):
                self.doc["passages"][1]["evidence"] = changed
                self.validate()

    def test_main_and_supplementary_panels_require_reasoning(self):
        for item in (self.e[0], self.e[4]):
            for field in ("previous", "principle", "controls", "sufficiency"):
                value = item.pop(field)
                with self.subTest(panel=item["id"], field=field), self.assertRaisesRegex(Invalid, field):
                    self.validate()
                item[field] = value

    def test_critical_review_and_questions_need_evidence(self):
        review = self.doc["review"]
        prompt = review["discussion"][0]
        for obj, key, invalid in [(review, "reasoning", " "), (review, "weaknesses", "TODO"),
                                  (review, "perspective_evidence", []), (review, "discussion", []),
                                  (prompt, "evidence", ["unknown"]), (prompt, "distinguish", ""),
                                  (prompt, "question", "一句陈述")]:
            old, obj[key] = obj[key], invalid
            with self.subTest(field=key), self.assertRaisesRegex(Invalid, key):
                self.validate()
            obj[key] = old

    def test_general_view_without_a_project_and_escaped_fields(self):
        previous_project = self.doc["reader"]["project"]
        self.doc["reader"] = {"discipline": "通用视角"}
        self.doc["review"]["inspiration"] = "关注连续的个体差异是否被分组阈值掩盖。"
        self.doc["review"]["perspective"] = "如果 x < y，不能直接推测 z。"
        html = render_html(self.doc, self.audit, self.validate(), self.images())
        self.assertIn("通用视角", html)
        self.assertIn("x &lt; y", html)
        self.assertNotIn(previous_project, html)
        self.doc["reader"].clear()
        with self.assertRaisesRegex(Invalid, "discipline"):
            self.validate()

    def test_legacy_inventory_must_not_claim_new_checks(self):
        self.doc["schema_version"] = self.audit["schema_version"] = 3
        self.doc.pop("reader")
        self.audit.pop("narrative")
        self.audit.pop("conflicts",None)
        for item in self.e:
            for field in ("conflict", "previous", "principle", "controls", "sufficiency"):
                item.pop(field, None)
        html = render_html(self.doc, self.audit, self.validate(), self.images())
        self.assertIn("第 3 版", html)
        self.assertNotIn('<article class="angle"', html)
        self.assertEqual(html.count("data-panel-image="), 5)
        self.audit["schema_version"] = 4
        with self.assertRaisesRegex(Invalid, "schema_version"):
            self.validate()

    def test_equal_primary_questions(self):
        d, a = theory()
        next_q = dict(d["questions"][0], id="Q2", ask="反例也否定非递减吗？")
        d["questions"].append(next_q)
        d["evidence"][0]["links"].append(dict(question="Q2", relation="limits", why="相等属于非递减。"))
        a["questions"]["Q2"] = ["P#第一段"]
        self.assertEqual(len(validate(d, a)["questions"]), 2)

    def test_no_question(self):
        self.doc["questions"] = []
        with self.assertRaisesRegex(Invalid, "questions"):
            self.validate()

    def test_no_retrofitted_conclusion(self):
        self.q["anchors"] = [dict(kind="claim", format="quote", at="P#Conclusion", text="A difference exists.")]
        with self.assertRaisesRegex(Invalid, "明示"):
            self.validate()

    def test_topic_instead_of_question(self):
        self.q["ask"] = "单核转录组研究"
        with self.assertRaisesRegex(Invalid, "问句"):
            self.validate()

    def test_missing_contrast(self):
        del self.q["distinguish"]
        with self.assertRaisesRegex(Invalid, "distinguish"):
            self.validate()

    def test_no_answer_disguised_as_question(self):
        self.q["ask"] = self.q["verdict"] + "？"
        with self.assertRaisesRegex(Invalid, "答案重复"):
            self.validate()

    def test_independent_clues_for_reconstruction(self):
        self.doc["questions"][1]["anchors"].pop()
        with self.assertRaisesRegex(Invalid, "重建"):
            self.validate()

    def test_primary_requires_decisive_evidence(self):
        self.q["key"] = ["F1A"]
        with self.assertRaisesRegex(Invalid, "背景"):
            self.validate()

    def test_unreferenced_finding(self):
        self.e[-1]["links"] = []
        with self.assertRaisesRegex(Invalid, "links"):
            self.validate()

    def test_missing_sequencing_view(self):
        del self.e[1]["domains"]["bioinformatics"]
        with self.assertRaisesRegex(Invalid, "evidence.*F1B"):
            self.validate()

    def test_missing_clinical_view_in_supplement(self):
        del self.e[4]["domains"]["clinical"]
        with self.assertRaisesRegex(Invalid, "evidence.*S1A"):
            self.validate()

    def test_empty_explanation(self):
        self.e[2]["domains"]["basic"] = "TODO"
        with self.assertRaisesRegex(Invalid, "F1C.basic"):
            self.validate()

    def test_no_pasted_explanations(self):
        self.e[1]["domains"]["clinical"] = self.e[1]["domains"]["bioinformatics"]
        with self.assertRaisesRegex(Invalid, "重复"):
            self.validate()

    def test_missing_interface(self):
        del self.e[2]["interface"]
        with self.assertRaisesRegex(Invalid, "interface"):
            self.validate()

    def test_no_unexplained_domain_jump(self):
        self.doc["bridges"] = []
        for i, e in enumerate(self.e):
            e["domains"] = {("clinical" if i == 0 else "basic"): "在本领域的解释"}
        with self.assertRaisesRegex(Invalid, "未核对衔接"):
            self.validate()

    def test_missing_source_passage(self):
        self.doc["passages"].pop(3)
        with self.assertRaisesRegex(Invalid, "passages.*results"):
            self.validate()

    def test_missing_panel_in_first_pass(self):
        self.e.pop(3)
        self.doc["passages"][2]["evidence"] = ["F1C"]
        with self.assertRaisesRegex(Invalid, "figures.*F1"):
            self.validate()

    def test_panel_explanation_must_be_complete(self):
        self.e[0]["readout"] = " "
        with self.assertRaisesRegex(Invalid, "readout"):
            self.validate()

    def test_no_grouped_panel(self):
        self.e[0]["label"] = "A–D"
        with self.assertRaisesRegex(Invalid, "合并"):
            self.validate()

    def test_missing_parameter(self):
        self.doc["methods"][0]["parameters"].pop()
        with self.assertRaisesRegex(Invalid, "methods.*M1"):
            self.validate()

    def test_missing_source_may_not_be_quoted(self):
        self.doc["mode"] = "partial"
        self.doc["sources"][0]["state"] = "missing"
        with self.assertRaisesRegex(Invalid, "缺失材料"):
            self.validate()

    def test_no_summary_as_verbatim(self):
        self.doc["mode"] = "full"
        self.doc["passages"][0].update(summary="示例", restriction="不可全文使用")
        with self.assertRaisesRegex(Invalid, "受限摘要"):
            self.validate()

    def test_no_unchecked_external_source(self):
        self.doc["sources"][0]["url"] = "javascript:alert(1)"
        with self.assertRaisesRegex(Invalid, "来源链接"):
            self.validate()

    def test_plain_text_cannot_insert_markup(self):
        d, a = theory()
        d["title"] = '<script src="https://invalid.example/">alert(1)</script>'
        html = render_html(d, a, validate(d, a), {})
        self.assertNotIn("<script", html)
        self.assertIn("&lt;script", render_ledger(d, a))

    def test_crop_coordinate_failure(self):
        self.e[2]["crop"]["box"][0] = -1
        with self.assertRaisesRegex(Invalid, "越界"):
            self.images()

    def test_clip_scale_or_axis(self):
        self.e[2]["crop"]["box"][3] = 1100
        with self.assertRaisesRegex(Invalid, "截断内容"):
            self.images()

    def test_missing_label(self):
        self.e[2]["crop"]["label_box"] = [2, 860, 90, 931]
        with self.assertRaisesRegex(Invalid, "标签被截断"):
            self.images()

    def test_neighbor_contamination(self):
        self.e[2]["crop"]["box"][2] = 990
        with self.assertRaisesRegex(Invalid, "误含|侵入"):
            self.images()

    def test_wrong_shared_legend(self):
        self.e[0]["crop"]["shared"] = ["missing"]
        with self.assertRaisesRegex(Invalid, "共用图例"):
            self.images()

    def test_cannot_reuse_approval_after_label_change(self):
        self.e[0]["label"] = "Z"
        with self.assertRaisesRegex(Invalid, "已变化"):
            self.images()

    def test_cannot_reuse_approval_after_recut(self):
        self.e[0]["crop"]["box"][0] += 1
        with self.assertRaisesRegex(Invalid, "已变化"):
            self.images()

    def test_no_invented_crop_review(self):
        self.audit["crops"].pop("S1A")
        with self.assertRaisesRegex(Invalid, "复核 S1A"):
            self.images()

    def test_uncertain_crop_requires_partial(self):
        self.e[1]["crop"] = {"unresolved": "共用轴与邻图交叠，仅能在整图内定位。"}
        with self.assertRaisesRegex(Invalid, "边界不确定"):
            self.images()
        self.doc["mode"] = "partial"
        del self.audit["crops"]["F1B"]
        html = render_html(self.doc, self.audit, self.validate(), self.images())
        self.assertIn("尚未准确划界", html)
        self.assertNotIn('data-panel-image="F1B"', html)
        self.assertIn('data-evidence="F1B"', html)

    def test_unavailable_image_does_not_erase_commentary(self):
        self.doc["mode"] = "partial"
        f = self.doc["figures"][1]
        f.pop("image")
        f["missing"] = "仅有图注。"
        self.e[4]["crop"] = {"unresolved": "图像未提供，仅核对图注。"}
        del self.audit["crops"]["S1A"]
        html = render_html(self.doc, self.audit, self.validate(), self.images())
        self.assertIn("仅有图注", html)
        self.assertIn("尚未准确划界", html)

    def test_local_assets_only(self):
        for name in ("../secret.png", "https://example.net/image.jpg", "C:/x.jpg"):
            with self.subTest(name=name):
                self.doc["figures"][0]["image"] = name
                with self.assertRaises(Invalid):
                    self.images()

    def test_no_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "d.json"
            path.write_text('{"a":1,"a":2}', encoding="utf-8")
            with self.assertRaisesRegex(Invalid, "重复 JSON"):
                read_json(path)

    def test_output_integrity_and_overwrite(self):
        d, a = theory()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            rd, au = folder / "reading.json", folder / "audit.json"
            for p, obj in [(rd, d), (au, a)]:
                p.write_text(json.dumps(obj), encoding="utf-8")
            dest = folder / "out"
            files = prepare(rd, au)
            publish(dest, files)
            verify(dest, files)
            with self.assertRaises(Invalid):
                publish(dest, files)
            for name in files:
                with self.subTest(name=name):
                    (dest / name).write_text("altered", encoding="utf-8")
                    with self.assertRaises(Invalid):
                        verify(dest, files)
                    (dest / name).write_bytes(files[name].encode("utf-8"))

    def test_supplement_wrongly_assigned_to_main(self):
        self.doc["figures"][1]["supplement"] = False
        with self.assertRaisesRegex(Invalid, "supplement"):
            self.validate()

    def test_unlabelled_requires_explanation(self):
        del self.e[2]["crop"]["label_box"]
        with self.assertRaisesRegex(Invalid, "unlabelled"):
            self.images()

    def test_repeated_asset_for_different_figures(self):
        self.doc["figures"][1]["image"] = "figure-1.png"
        with self.assertRaisesRegex(Invalid, "重复使用"):
            self.images()

    def test_label_order_matters_even_if_count_matches(self):
        self.audit["figures"]["F1"] = ["A", "B", "D", "C"]
        with self.assertRaisesRegex(Invalid, "figures.*F1"):
            self.validate()

    def test_partial_with_fewer_materials(self):
        d, a = theory()
        d["mode"] = "partial"
        d["questions"][0].update(origin="tentative", ambiguity="仅获得包含条件的正文。")
        d["passages"][0] = dict(id="B", section="body", at="P#第2段", summary="相邻项相等。",
                                 restriction="只可使用概述。", comment="可见这条反例。", evidence=["X"])
        html = render_html(d, a, validate(d, a), {})
        self.assertIn("暂定读法", html)
        self.assertIn("内容概述", html)

    def test_input_figure_size_requires_original_coordinates(self):
        self.doc["figures"][0]["size"] = [720, 700]
        with self.assertRaisesRegex(Invalid, "实际尺寸"):
            self.images()

    def test_package_has_only_one_entry_point_and_no_broken_manuals(self):
        self.assertEqual(list(ROOT.rglob("SKILL.md")), [SCRIPTS.parent / "SKILL.md"])
        for path in [ROOT / "README.md", *SCRIPTS.parent.rglob("*.md"), DEMO / "source.md"]:
            raw = path.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)\s]+)\)", raw):
                if not link.startswith(("http:", "https:", "#")):
                    target = (path.parent / link.split("#")[0]).resolve()
                    self.assertTrue(target.exists(), (path.name, link))
                    if path.is_relative_to(SCRIPTS.parent):
                        self.assertTrue(target.is_relative_to(SCRIPTS.parent))
        self.assertIn("$slr-paperreaing-pro", (SCRIPTS.parent / "agents" / "openai.yaml").read_text(encoding="utf-8"))

    def test_command_line_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for script, action in (("panels.py", "preview"), ("reader.py", "check"),
                                   ("reader.py", "build"), ("reader.py", "verify")):
                args = [sys.executable, str(SCRIPTS / script), action, str(DEMO / "reading.json")]
                if action != "preview":
                    args += [str(DEMO / "audit.json")]
                if action != "check":
                    args += ["--out", str(folder / ("qc" if action == "preview" else "output"))]
                result = subprocess.run(args, capture_output=True)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(list((folder / "qc").glob("*-overview.png"))), 2)
            self.assertEqual(len(list((folder / "output").iterdir())), 2)


if __name__ == "__main__":
    unittest.main()
