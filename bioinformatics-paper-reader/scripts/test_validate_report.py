#!/usr/bin/env python3
"""Self-test for the structured report validator."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from validate_report import validate_report


def field(name: str, length: int, evidence: bool = False) -> str:
    prefix = "Reported: " if evidence else ""
    return f'<div data-field="{name}">{prefix}{"x" * length}</div>'


def valid_html() -> str:
    panel_fields = {
        "visual-evidence": 30,
        "purpose": 24,
        "data-unit": 24,
        "how-to-read": 48,
        "reported-method": 36,
        "direct-result": 30,
        "conclusion-meaning": 42,
        "article-specific-teaching": 90,
        "limitations": 42,
        "logic-connection": 30,
    }
    table_fields = {
        "question": 24,
        "structure": 36,
        "data-unit": 24,
        "reported-method": 30,
        "key-results": 42,
        "interpretation": 42,
        "limitations": 36,
        "logic-connection": 24,
    }
    method_fields = {
        "role": 42,
        "input": 30,
        "operation-chain": 70,
        "software": 30,
        "parameters": 48,
        "customary-context": 60,
        "output-result": 42,
        "missing-risks": 48,
        "reproduction-steps": 70,
    }

    def fields(values: dict[str, int], evidence_names: set[str]) -> str:
        return "".join(
            field(name, length, name in evidence_names) for name, length in values.items()
        )

    return (
        "<html><body>"
        '<section data-panel-id="fig-1a">'
        + fields(panel_fields, {"reported-method"})
        + "</section>"
        '<section data-table-id="table-1">'
        + fields(table_fields, {"reported-method"})
        + "</section>"
        '<section data-method-id="method-one">'
        + fields(method_fields, {"software", "parameters"})
        + "</section></body></html>"
    )


def main() -> int:
    valid_manifest = {
        "panels": [
            {"id": "fig-1a", "label": "Figure 1A", "kind": "main", "source": "p1"}
        ],
        "tables": [
            {"id": "table-1", "label": "Table 1", "kind": "main", "source": "p2"}
        ],
        "methods": [{"id": "method-one", "name": "Method one", "source": "Methods"}],
    }
    invalid_manifest = {
        **valid_manifest,
        "panels": [
            {
                "id": "fig-8a-b",
                "label": "Figure 8A-B",
                "kind": "main",
                "source": "p8",
            }
        ],
    }

    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        manifest_path = root / "manifest.json"
        html_path = root / "report.html"

        manifest_path.write_text(json.dumps(valid_manifest), encoding="utf-8")
        html_path.write_text(valid_html(), encoding="utf-8")
        positive_errors = validate_report(manifest_path, html_path)
        if positive_errors:
            raise AssertionError(f"Positive test failed: {positive_errors}")

        final_path = root / "final.html"
        finalize_path = Path(__file__).with_name("finalize_report.py")
        finalized = subprocess.run(
            [
                sys.executable,
                str(finalize_path),
                str(html_path),
                str(final_path),
                "--manifest",
                str(manifest_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if finalized.returncode != 0 or not final_path.is_file():
            raise AssertionError(
                "Finalization gate positive test failed: "
                f"stdout={finalized.stdout!r}, stderr={finalized.stderr!r}"
            )

        manifest_path.write_text(json.dumps(invalid_manifest), encoding="utf-8")
        negative_errors = validate_report(manifest_path, html_path)
        if not any("Grouped panel entry" in error for error in negative_errors):
            raise AssertionError(f"Grouped-panel negative test failed: {negative_errors}")

        manifest_path.write_text(json.dumps(valid_manifest), encoding="utf-8")
        html_path.write_text("<html><body><h1>Old unstructured report</h1></body></html>", encoding="utf-8")
        missing_errors = validate_report(manifest_path, html_path)
        if not any("Missing panels card" in error for error in missing_errors):
            raise AssertionError(f"Unstructured-report negative test failed: {missing_errors}")

        duplicate_manifest = {
            **valid_manifest,
            "panels": [
                {"id": "fig-1a", "label": "Figure 1A", "kind": "main", "source": "p1"},
                {"id": "fig-1b", "label": "Figure 1B", "kind": "main", "source": "p1"},
            ],
        }
        duplicate_html = valid_html().replace(
            "</body>",
            valid_html().split('<section data-panel-id="fig-1a">', 1)[1]
            .split("</section>", 1)[0]
            .join(['<section data-panel-id="fig-1b">', "</section>"])
            + "</body>",
        )
        manifest_path.write_text(json.dumps(duplicate_manifest), encoding="utf-8")
        html_path.write_text(duplicate_html, encoding="utf-8")
        duplicate_errors = validate_report(manifest_path, html_path)
        if not any("exact boilerplate reused" in error for error in duplicate_errors):
            raise AssertionError(f"Boilerplate negative test failed: {duplicate_errors}")

        shared_sentence = "This deliberately long teaching sentence is copied across two panels without change"
        sentence_html = duplicate_html.replace(
            "x" * 90,
            shared_sentence + ". Unique ending one " + "x" * 30,
            1,
        ).replace(
            "x" * 90,
            shared_sentence + ". Unique ending two " + "y" * 30,
            1,
        )
        html_path.write_text(sentence_html, encoding="utf-8")
        sentence_errors = validate_report(manifest_path, html_path)
        if not any(shared_sentence[:40] in error for error in sentence_errors):
            raise AssertionError(f"Reused-sentence negative test failed: {sentence_errors}")

        similar_html = duplicate_html.replace(
            "x" * 90,
            "a" * 88 + "bc",
            1,
        ).replace(
            "x" * 90,
            "a" * 88 + "de",
            1,
        )
        html_path.write_text(similar_html, encoding="utf-8")
        similar_errors = validate_report(manifest_path, html_path)
        if not any("too similar" in error for error in similar_errors):
            raise AssertionError(f"Similarity negative test failed: {similar_errors}")

    print("validate_report.py self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
