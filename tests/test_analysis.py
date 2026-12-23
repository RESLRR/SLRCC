"""Optional v4 analysis records and their independent source inventory."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "mixed"
sys.path.insert(0, str(ROOT / "slr-paperreaing-pro" / "scripts"))

from validation import Invalid, read_json, validate  # noqa: E402


class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.doc = read_json(DEMO / "reading.json")
        self.audit = read_json(DEMO / "audit.json")
        self.review = self.doc["review"]
        self.items = {e["id"]: e for e in self.doc["evidence"]}
        for key in ("selections", "mechanisms"):
            self.review.pop(key, None)
        for key in ("selections", "mechanisms", "conflicts"):
            self.audit.pop(key, None)
        for e in self.items.values():
            e.pop("conflict", None)
            e.pop("layout", None)

    def validate(self):
        return validate(self.doc, self.audit)

    def selection(self):
        row = dict(source="T1", rationale="作者未报告选择依据。", limit="样本来自同一队列。",
                   candidates=[
                       dict(name="I 型", observation="有转录数据。", decision="进入成像比较。",
                            followup=["F1C", "S1A"]),
                       dict(name="II 型", observation="同样有转录数据。", decision="未见后续成像。",
                            followup=[])])
        self.review["selections"] = [row]
        self.audit["selections"] = {"T1": {"I 型": ["F1C", "S1A"], "II 型": []}}
        return row

    def mechanism(self):
        row = dict(claim="构成差异足以解释观察", model="测序子集", status="challenged",
                   evidence=["F1B", "F1C"], limit="未确定时间先后。")
        self.review["mechanisms"] = [row]
        self.audit["mechanisms"] = [["构成差异足以解释观察", "challenged", ["F1B", "F1C"]]]
        return row

    def conflicts(self):
        self.items["F1C"]["conflict"] = "点位置与数字标注不符。"
        self.items["F1B"]["conflict"] = "数值标签与点的横坐标不同。"
        self.audit["conflicts"] = ["F1B", "F1C"]

    def test_optional_and_independent(self):
        self.validate()
        self.selection()
        self.validate()
        self.mechanism()
        self.conflicts()
        self.validate()

    def test_legacy_cannot_ignore_extensions(self):
        self.doc["schema_version"] = self.audit["schema_version"] = 3
        self.audit.pop("narrative")
        self.validate()
        for obj, key, value in ((self.review, "selections", []), (self.review, "mechanisms", []),
                                (self.items["T1"], "conflict", "表内人数不同。"),
                                (self.items["F1C"], "layout", "wide"),
                                (self.audit, "conflicts", []), (self.audit, "selections", {}),
                                (self.audit, "mechanisms", [])):
            obj[key] = value
            with self.subTest(key=key), self.assertRaisesRegex(Invalid, "第 3 版"):
                self.validate()
            del obj[key]

    def test_layout_is_a_panel_only_display_option(self):
        for layout in ("auto", "wide"):
            self.items["F1C"]["layout"] = layout
            self.validate()
        self.items["F1C"]["layout"] = "portrait"
        with self.assertRaisesRegex(Invalid, "F1C.layout"):
            self.validate()
        del self.items["F1C"]["layout"]
        self.items["T1"]["layout"] = "wide"
        with self.assertRaisesRegex(Invalid, "T1.layout"):
            self.validate()

    def test_no_empty_or_unchecked_entries(self):
        for key in ("selections", "mechanisms"):
            self.review[key] = []
            with self.subTest(key=key), self.assertRaisesRegex(Invalid, key):
                self.validate()
            del self.review[key]
        self.selection()
        self.mechanism()
        self.conflicts()
        for key in ("selections", "mechanisms", "conflicts"):
            inventory = self.audit.pop(key)
            with self.subTest(key=key), self.assertRaisesRegex(Invalid, key):
                self.validate()
            self.audit[key] = inventory

    def test_all_fields_required(self):
        selection = self.selection()
        mechanism = self.mechanism()
        for obj in (selection, selection["candidates"][1], mechanism):
            for key in list(obj):
                value = obj.pop(key)
                with self.subTest(key=key), self.assertRaisesRegex(Invalid, key):
                    self.validate()
                obj[key] = value

    def test_candidate_names_and_paths(self):
        row = self.selection()
        candidate = row["candidates"][1]
        for obj, key, value in ((row, "source", "unknown"), (row, "candidates", []),
                                (candidate, "name", " I型 "), (candidate, "decision", "TODO"),
                                (candidate, "followup", ["T1"]), (candidate, "followup", ["unknown"]),
                                (candidate, "followup", ["S1A", "S1A"])):
            old, obj[key] = obj[key], value
            with self.subTest(key=key, value=value), self.assertRaisesRegex(Invalid, key):
                self.validate()
            obj[key] = old
        self.review["selections"].append(deepcopy(row))
        with self.assertRaisesRegex(Invalid, "重复筛选来源"):
            self.validate()

    def test_independent_inventory_keeps_unselected_names_and_followup_order(self):
        self.selection()
        audit = self.audit["selections"]["T1"]
        audit["I 型"].reverse()
        with self.assertRaisesRegex(Invalid, "selections.*T1"):
            self.validate()
        audit["I 型"].reverse()
        del audit["II 型"]
        with self.assertRaisesRegex(Invalid, "selections.*T1"):
            self.validate()

    def test_mechanism_claims_and_evidence(self):
        row = self.mechanism()
        for key, value in (("status", "proven"), ("evidence", []), ("evidence", ["unknown"]),
                           ("evidence", ["F1C", "F1C"]), ("model", " "), ("limit", "TBD")):
            old, row[key] = row[key], value
            with self.subTest(key=key, value=value), self.assertRaisesRegex(Invalid, key):
                self.validate()
            row[key] = old
        self.review["mechanisms"].append(dict(row, claim=" " + row["claim"]))
        with self.assertRaisesRegex(Invalid, "重复机制主张"):
            self.validate()

    def test_status_and_evidence_order_require_rereading(self):
        row = self.mechanism()
        row["status"] = "partial"
        with self.assertRaisesRegex(Invalid, "独立复核 mechanisms"):
            self.validate()
        row["status"] = "challenged"
        row["evidence"].reverse()
        with self.assertRaisesRegex(Invalid, "独立复核 mechanisms"):
            self.validate()

    def test_method_only_can_identify_an_unresolved_claim(self):
        row = self.mechanism()
        item = self.items["E1"]
        item["kind"] = self.audit["evidence"]["E1"][0] = "method_only"
        for link in item["links"]:
            link["relation"] = "inconclusive"
        row["evidence"] = ["E1"]
        self.audit["mechanisms"][0][2] = ["E1"]
        for status in ("supported", "partial", "challenged"):
            row["status"] = self.audit["mechanisms"][0][1] = status
            with self.subTest(status=status), self.assertRaisesRegex(Invalid, "只有方法说明"):
                self.validate()
        row["status"] = self.audit["mechanisms"][0][1] = "unresolved"
        self.validate()
        row["status"] = self.audit["mechanisms"][0][1] = "partial"
        row["evidence"].append("F1C")
        self.audit["mechanisms"][0][2].append("F1C")
        self.validate()

    def test_conflicts_are_specific_sorted_and_bidirectional(self):
        self.conflicts()
        self.validate()
        self.audit["conflicts"].reverse()
        with self.assertRaisesRegex(Invalid, "独立复核 conflicts"):
            self.validate()
        self.audit["conflicts"].reverse()
        self.items["F1C"]["conflict"] = " "
        with self.assertRaisesRegex(Invalid, "F1C.conflict"):
            self.validate()
        del self.items["F1C"]["conflict"], self.items["F1B"]["conflict"]
        with self.assertRaisesRegex(Invalid, "独立复核 conflicts"):
            self.validate()


if __name__ == "__main__":
    unittest.main()
