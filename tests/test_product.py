"""Offline checks for the public package and its self-contained landing page."""

import hashlib
import io
import re
import sys
import unittest
from base64 import b64decode, b64encode
from html import unescape
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import build_product as product  # noqa: E402

SLUG = "slr-paperreaing-pro"
SOURCE = f"https://github.com/RESLRR/SLRCC/tree/SLR-PAPERREAING-PRO/{SLUG}"


class ProductTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.package = product.make_package()
        cls.sample, lessons = product.public_sample()
        cls.page = product.render(cls.package, cls.sample, lessons)

    def test_single_skill_with_normalized_sources(self):
        with ZipFile(io.BytesIO(self.package)) as archive:
            names = archive.namelist()
            self.assertEqual(names, sorted(f"{SLUG}/{name}" for name in product.PACKAGE))
            self.assertIn(f"{SLUG}/SKILL.md", names)
            for script in ("reader.py", "render.py", "panels.py", "validation.py", "reader.css",
                           "navigation.py", "navigate.js", "navigation.css", "controls.html"):
                self.assertIn(f"{SLUG}/scripts/{script}", names)
            for name in names:
                self.assertRegex(name, rf"^{SLUG}/(SKILL\.md|agents/openai\.yaml|references/[\w-]+\.md|"
                                       r"scripts/[\w-]+\.(py|html|css|js))$")
                self.assertEqual(archive.read(name), (ROOT / name).read_text(encoding="utf-8").encode())

    def test_rejects_other_manuscripts_before_rendering(self):
        for raw in ('{"mode":"full","paper_id":"DEMO-R-01"}', '{"mode":"demo","paper_id":"OTHER"}'):
            with patch.object(Path, "read_text", return_value=raw), patch.object(product, "prepare") as prepare:
                with self.assertRaisesRegex(ValueError, "fictional"):
                    product.public_sample()
                prepare.assert_not_called()

    def test_embedded_files_match_downloads(self):
        for pattern, expected in (
            (r'data:application/zip;base64,([^"]+)', self.package),
            (r'data:text/markdown;charset=utf-8;base64,([^"]+)', self.sample["ledger.md"].encode()),
            (r'id="source-demo"[^>]*>([^<]+)', self.sample["report.html"].encode()),
        ):
            encoded, = re.findall(pattern, self.page)
            self.assertEqual(b64decode(encoded, validate=True), expected)
        self.assertTrue(hashlib.sha256(self.package).hexdigest() in self.page, "Missing ZIP checksum")

    def test_offline_demo_inherits_compatible_script_policy(self):
        # A blob opened from the local page must satisfy both documents' policies.
        required = set()
        for document in (self.sample["report.html"], self.page):
            script, = re.findall(r"<script>(.*?)</script>", document, re.S)
            digest = b64encode(hashlib.sha256(script.encode()).digest()).decode()
            required.add(f"'sha256-{digest}'")
            policy = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', document)[1]
            self.assertEqual(set(re.search(r"script-src ([^;]+)", policy)[1].split()), required)

    def test_agent_neutral_installation(self):
        prompt = unescape(re.search(r'id="instruction"[^>]*>([^<]+)', self.page)[1])
        self.assertIn(SOURCE, prompt)
        self.assertNotIn("$skill-installer", prompt)
        self.assertNotIn("codex", prompt.lower())
        self.assertIn("SKILL.md", prompt)
        cli = unescape(re.search(r'id="cli-command"[^>]*>([^<]+)', self.page)[1])
        self.assertEqual(cli, f"npx skills add {SOURCE}")
        self.assertIn("https://reslrr.github.io/SLRCC/pro/SLR-PAPERREAING-PRO.zip",
                      re.findall(r'href="(https://[^"]+)"', self.page))
