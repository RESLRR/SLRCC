#!/usr/bin/env python3
"""Self-test for the clinical whole-figure bilingual report validator."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

from validate_report import validate_report


def field(name: str, length: int, marker: str) -> str:
    return f'<div data-field="{name}">{name} {marker * length}</div>'


PANEL_FIELDS = {
    "method-used": 60,
    "settings-parameters": 90,
    "panel-conclusion": 70,
}

PARAMETER_ITEMS = [
    {
        "id": f"method-one-{category}",
        "name": category,
        "category": category,
        "methods_state": "Reported",
        "methods_source": "Methods, Statistical analysis",
        "legend_state": "NotApplicable",
        "legend_source": "No applicable figure-legend statement",
        "state": "Reported",
    }
    for category in (
        "cohort-eligibility",
        "time-axis-window",
        "variable-definition",
        "missing-data",
        "software-version",
        "model-specification",
        "validation-sensitivity",
    )
]


def panel_card(panel_id: str, marker: str = "p") -> str:
    fields = "".join(
        field(name, length, marker) for name, length in PANEL_FIELDS.items()
    )
    return f'<section data-panel-id="{panel_id}">{fields}</section>'


def text_card(text_id: str, kind: str, marker: str) -> str:
    kind_fields = {
        "abstract": {"plain-language-meaning": 45, "claims-evidence-map": 50},
        "result": {},
        "discussion": {
            "author-argument": 42,
            "evidence-link": 42,
            "clinical-implication": 42,
            "citations-critique": 42,
        },
        "conclusion": {
            "supported-conclusion": 42,
            "clinical-applicability": 42,
            "evidence-boundary": 42,
        },
    }
    text_lengths = {
        "abstract": (220, 120),
        "result": (45, 45),
        "discussion": (80, 50),
        "conclusion": (45, 45),
    }
    original_length, translation_length = text_lengths[kind]
    original = field("original", original_length, marker).replace(
        'data-field="original"', 'class="original" data-field="original"'
    )
    translation = field("translation", translation_length, marker.upper()).replace(
        'data-field="translation"', 'class="translation" data-field="translation"'
    )
    content = field("source-locator", 24, marker)
    if kind == "result":
        content += original + translation
        classes = "text-card"
    else:
        content += '<div class="bilingual-grid">' + original + translation + "</div>"
        classes = "text-card bilingual"
    content += "".join(
        field(name, length, marker) for name, length in kind_fields[kind].items()
    )
    return f'<section class="{classes}" data-text-id="{text_id}">{content}</section>'


def valid_html(extra_panel: str = "") -> str:
    table_fields = {
        "question": 24,
        "structure": 42,
        "cohort-time-axis": 36,
        "reported-method": 36,
        "key-results": 48,
        "effect-interpretation": 48,
        "clinical-meaning": 48,
        "bias-limitations": 52,
        "logic-connection": 30,
        "reproduction-needs": 42,
    }
    method_fields = {
        "role": 42,
        "design-input": 42,
        "eligibility-time-zero": 48,
        "variable-operationalization": 52,
        "operation-chain": 70,
        "model-specification": 52,
        "software": 30,
        "methods-legend-crosscheck": 60,
        "parameters-thresholds": 55,
        "missing-data": 42,
        "assumptions-diagnostics": 52,
        "validation-sensitivity": 42,
        "customary-context": 60,
        "output-result": 42,
        "missing-risks": 48,
        "reproduction-steps": 70,
    }

    figure = (
        '<section class="figure-group" data-figure-id="fig-1" data-layout="figure-left-text-right">'
        '<div class="figure-reader"><div class="figure-visual">'
        '<img src="whole.png" alt="Complete Figure 1" data-image-role="complete-figure">'
        '</div><div class="figure-commentary">'
        + text_card("result-fig-1-1", "result", "r")
        + panel_card("fig-1a")
        + extra_panel
        + "</div></div></section>"
    )
    table = '<section data-table-id="table-1">' + "".join(
        field(name, length, "t")
        for name, length in table_fields.items()
    ) + "</section>"
    method_parts = []
    for name, length in method_fields.items():
        if name == "parameters-thresholds":
            markers = "".join(
                f'<div data-parameter-id="{item["id"]}">'
                f'<div data-evidence-part="author-statement"><strong>作者怎么做/文章写了什么：</strong>{item["name"]}采用文中给出的具体设置，明确说明该参数在本分析中的作用。</div>'
                f'<div data-evidence-part="source-check"><strong>证据在哪里：</strong>Methods来源为{item["methods_source"]}；图注来源为{item["legend_source"]}。</div>'
                '<div data-evidence-part="meaning-impact"><strong>这意味着什么：</strong>该设置会影响分析结果的解释；复现时应按原文执行，若信息缺失则说明无法完全复现，但不据此单独否定结果。</div>'
                '</div>'
                for item in PARAMETER_ITEMS
            )
            method_parts.append(
                '<div data-field="parameters-thresholds">Clinical parameters and thresholds '
                + "m" * length
                + markers
                + "</div>"
            )
        else:
            method_parts.append(field(name, length, "m"))
    method = '<section data-method-id="method-one">' + "".join(method_parts) + "</section>"
    return (
        "<html><head><style>"
        ".figure-reader {display:grid;grid-template-columns:1.1fr .9fr;}"
        ".figure-visual {position:sticky;top:16px;}"
        ".bilingual-grid {display:grid;grid-template-columns:1fr 1fr;}"
        "@media (max-width:900px){.figure-reader,.bilingual-grid{grid-template-columns:1fr;}.figure-visual{position:static;}}"
        "</style></head><body>"
        + text_card("abstract", "abstract", "a")
        + figure
        + table
        + text_card("discussion-1", "discussion", "d")
        + '<a href="https://pubmed.ncbi.nlm.nih.gov/12345678/">Verified citation</a>'
        + text_card("conclusion", "conclusion", "c")
        + method
        + "</body></html>"
    )


def valid_ledger() -> str:
    inventory = {
        "main_figures": ["fig-1"],
        "main_panels": {"fig-1": ["fig-1a"]},
        "main_tables": ["table-1"],
        "supplementary_figures": [],
        "supplementary_tables": [],
        "analysis_items": ["method-one"],
    }
    return (
        "# Methods and workload ledger\n\n"
        "## Figure, panel, table, and analysis inventory\n\n"
        "<!-- workload-inventory:\n"
        + json.dumps(inventory, ensure_ascii=False, indent=2)
        + "\n-->\n\n"
        "- Main figures: 1 (`fig-1`)\n"
        "- Main panels: Figure 1 = 1; total = 1\n"
        "- Main tables: 1 (`table-1`)\n"
        "- Supplementary figures: 0\n"
        "- Supplementary tables: 0\n"
        "- Analysis items: `method-one`\n"
    )


def main() -> int:
    valid_manifest = {
        "study_profile": {
            "design": "retrospective-cohort",
            "data_source": "single-center cohort",
            "tags": ["observational"],
            "source": "Methods",
        },
        "figures": [
            {"id": "fig-1", "label": "Figure 1", "kind": "main", "source": "p1"}
        ],
        "panels": [
            {
                "id": "fig-1a",
                "label": "Figure 1A",
                "figure_id": "fig-1",
                "kind": "main",
                "source": "p1",
            }
        ],
        "texts": [
            {"id": "abstract", "label": "Abstract", "kind": "abstract", "source": "p1"},
            {
                "id": "result-fig-1-1",
                "label": "Result for Figure 1",
                "kind": "result",
                "figure_id": "fig-1",
                "source": "p2",
            },
            {
                "id": "discussion-1",
                "label": "Discussion 1",
                "kind": "discussion",
                "source": "p3",
            },
            {
                "id": "conclusion",
                "label": "Conclusion",
                "kind": "conclusion",
                "source": "p4",
            },
        ],
        "tables": [
            {"id": "table-1", "label": "Table 1", "kind": "main", "source": "p2"}
        ],
        "methods": [
            {
                "id": "method-one",
                "name": "Method one",
                "source": "Methods",
                "parameter_items": PARAMETER_ITEMS,
            }
        ],
    }

    with tempfile.TemporaryDirectory() as temp_dir:
        root = Path(temp_dir)
        manifest_path = root / "manifest.json"
        html_path = root / "report.html"
        ledger_path = root / "ledger.md"
        (root / "whole.png").write_bytes(b"test-image")

        manifest_path.write_text(json.dumps(valid_manifest), encoding="utf-8")
        html_path.write_text(valid_html(), encoding="utf-8")
        ledger_path.write_text(valid_ledger(), encoding="utf-8")
        positive_errors = validate_report(manifest_path, html_path, ledger_path)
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
                "--ledger",
                str(ledger_path),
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

        invalid_grouped = json.loads(json.dumps(valid_manifest))
        invalid_grouped["panels"][0]["id"] = "fig-1a-b"
        invalid_grouped["panels"][0]["label"] = "Figure 1A-B"
        manifest_path.write_text(json.dumps(invalid_grouped), encoding="utf-8")
        grouped_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("Grouped panel entry" in error for error in grouped_errors):
            raise AssertionError(f"Grouped-panel negative test failed: {grouped_errors}")

        mimic_manifest = json.loads(json.dumps(valid_manifest))
        mimic_manifest["study_profile"]["tags"] = ["mimic-eicu"]
        manifest_path.write_text(json.dumps(mimic_manifest), encoding="utf-8")
        mimic_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("database-version" in error for error in mimic_errors):
            raise AssertionError(f"MIMIC-category negative test failed: {mimic_errors}")

        no_result_manifest = json.loads(json.dumps(valid_manifest))
        no_result_manifest["texts"] = [
            item for item in no_result_manifest["texts"] if item["kind"] != "result"
        ]
        manifest_path.write_text(json.dumps(no_result_manifest), encoding="utf-8")
        no_result_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("conclusion-bearing result" in error for error in no_result_errors):
            raise AssertionError(f"Missing-Results negative test failed: {no_result_errors}")

        manifest_path.write_text(json.dumps(valid_manifest), encoding="utf-8")
        html_path.write_text("<html><body><h1>Old report</h1></body></html>", encoding="utf-8")
        missing_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("Missing figures card" in error for error in missing_errors):
            raise AssertionError(f"Unstructured-report negative test failed: {missing_errors}")

        two_images = valid_html().replace(
            '<img src="whole.png" alt="Complete Figure 1" data-image-role="complete-figure">',
            '<img src="whole.png" alt="Complete Figure 1" data-image-role="complete-figure"><img src="whole.png" alt="Repeated Figure 1">',
        )
        html_path.write_text(two_images, encoding="utf-8")
        image_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("expected exactly one complete image" in error for error in image_errors):
            raise AssertionError(f"Repeated-image negative test failed: {image_errors}")

        panel_crop = valid_html().replace(
            '<section data-panel-id="fig-1a">',
            '<section data-panel-id="fig-1a"><img src="whole.png" alt="Panel crop">',
        )
        html_path.write_text(panel_crop, encoding="utf-8")
        crop_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("panel crops or images are forbidden" in error for error in crop_errors):
            raise AssertionError(f"Panel-crop negative test failed: {crop_errors}")

        outside_image = valid_html().replace(
            "<body>", '<body><img src="whole.png" alt="Outside figure">', 1
        )
        html_path.write_text(outside_image, encoding="utf-8")
        outside_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("Images outside figure groups are forbidden" in error for error in outside_errors):
            raise AssertionError(f"Outside-image negative test failed: {outside_errors}")

        missing_image = valid_html().replace('src="whole.png"', 'src="missing.png"', 1)
        html_path.write_text(missing_image, encoding="utf-8")
        missing_image_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("image source does not exist" in error for error in missing_image_errors):
            raise AssertionError(f"Missing-image negative test failed: {missing_image_errors}")

        result = text_card("result-fig-1-1", "result", "r")
        nested_result = result[:-10] + panel_card("fig-1a") + "</section>"
        nested_panel = valid_html().replace(panel_card("fig-1a"), "", 1).replace(
            result, nested_result, 1
        )
        html_path.write_text(nested_panel, encoding="utf-8")
        nested_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("must be a direct child card" in error for error in nested_errors):
            raise AssertionError(f"Nested-card negative test failed: {nested_errors}")

        bloated_panel = valid_html().replace(
            '<section data-panel-id="fig-1a">',
            '<section data-panel-id="fig-1a"><div data-field="bias-limitations">'
            + "x" * 80
            + "</div>",
            1,
        )
        html_path.write_text(bloated_panel, encoding="utf-8")
        bloated_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("unexpected fields are forbidden" in error for error in bloated_errors):
            raise AssertionError(f"Bloated-panel negative test failed: {bloated_errors}")

        nonsticky = valid_html().replace(".figure-visual {position:sticky;top:16px;}", "")
        html_path.write_text(nonsticky, encoding="utf-8")
        sticky_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("position:sticky" in error for error in sticky_errors):
            raise AssertionError(f"Sticky-image negative test failed: {sticky_errors}")
        result = text_card("result-fig-1-1", "result", "r")
        result_outside_commentary = valid_html().replace(result, "", 1).replace(
            "</div></div></section>", "</div></div>" + result + "</section>", 1
        )
        html_path.write_text(result_outside_commentary, encoding="utf-8")
        result_column_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("right commentary column" in error for error in result_column_errors):
            raise AssertionError(
                f"Result-column negative test failed: {result_column_errors}"
            )
        result_after_panel = valid_html().replace(
            result + panel_card("fig-1a"), panel_card("fig-1a") + result, 1
        )
        html_path.write_text(result_after_panel, encoding="utf-8")
        result_order_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any(
            "before all panel cards" in error for error in result_order_errors
        ):
            raise AssertionError(
                f"Result-order negative test failed: {result_order_errors}"
            )
        unmapped_manifest = json.loads(json.dumps(valid_manifest))
        del unmapped_manifest["texts"][1]["figure_id"]
        visible_status = valid_html().replace(
            '<div data-field="panel-conclusion">',
            '<div data-field="panel-conclusion">Reported: ',
            1,
        )
        html_path.write_text(visible_status, encoding="utf-8")
        status_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any(
            "do not expose evidence-state prefixes" in error for error in status_errors
        ):
            raise AssertionError(f"Visible-status negative test failed: {status_errors}")

        manifest_path.write_text(json.dumps(unmapped_manifest), encoding="utf-8")
        html_path.write_text(valid_html(), encoding="utf-8")
        mapping_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("expected direct parent figure none" in error for error in mapping_errors):
            raise AssertionError(f"Figure-text mapping negative test failed: {mapping_errors}")

        manifest_path.write_text(json.dumps(valid_manifest), encoding="utf-8")
        no_translation = valid_html().replace(
            field("translation", 50, "D").replace(
                'data-field="translation"', 'class="translation" data-field="translation"'
            ),
            '<div class="translation" data-field="translation"></div>',
            1,
        )
        html_path.write_text(no_translation, encoding="utf-8")
        translation_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("missing field 'translation'" in error for error in translation_errors):
            raise AssertionError(f"Missing-translation negative test failed: {translation_errors}")

        original = field("original", 45, "c").replace(
            'data-field="original"', 'class="original" data-field="original"'
        )
        translation = field("translation", 45, "C").replace(
            'data-field="translation"', 'class="translation" data-field="translation"'
        )
        identical_translation = (
            '<div class="translation" data-field="translation">'
            + original.split(">", 1)[1].rsplit("</div>", 1)[0]
            + "</div>"
        )
        html_path.write_text(
            valid_html().replace(translation, identical_translation, 1), encoding="utf-8"
        )
        identical_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("translation is identical" in error for error in identical_errors):
            raise AssertionError(f"Identical-translation negative test failed: {identical_errors}")

        hidden_translation = valid_html().replace(
            'class="translation" data-field="translation">translation D',
            'class="translation" data-field="translation" hidden>translation D',
            1,
        )
        html_path.write_text(hidden_translation, encoding="utf-8")
        hidden_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("hidden field content is forbidden" in error for error in hidden_errors):
            raise AssertionError(f"Hidden-translation negative test failed: {hidden_errors}")

        hidden_report = valid_html().replace("<body>", "<body hidden>", 1)
        html_path.write_text(hidden_report, encoding="utf-8")
        hidden_report_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("hidden cards are forbidden" in error for error in hidden_report_errors):
            raise AssertionError(f"Hidden-ancestor negative test failed: {hidden_report_errors}")

        duplicate_translation = valid_html().replace(translation, translation + translation, 1)
        html_path.write_text(duplicate_translation, encoding="utf-8")
        duplicate_field_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("expected exactly one field, found 2" in error for error in duplicate_field_errors):
            raise AssertionError(f"Duplicate-field negative test failed: {duplicate_field_errors}")

        missing_parameter = valid_html().replace(
            f' data-parameter-id="{PARAMETER_ITEMS[0]["id"]}"', "", 1
        )
        html_path.write_text(missing_parameter, encoding="utf-8")
        parameter_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("parameter item coverage/order mismatch" in error for error in parameter_errors):
            raise AssertionError(f"Parameter-coverage negative test failed: {parameter_errors}")

        fake_parameter = valid_html().replace(
            f' data-parameter-id="{PARAMETER_ITEMS[0]["id"]}"', "", 1
        ).replace(
            '<section data-method-id="method-one">',
            '<section data-method-id="method-one">'
            f'<span data-parameter-id="{PARAMETER_ITEMS[0]["id"]}"></span>',
            1,
        )
        html_path.write_text(fake_parameter, encoding="utf-8")
        fake_parameter_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("marker must be inside" in error for error in fake_parameter_errors):
            raise AssertionError(f"Fake-parameter negative test failed: {fake_parameter_errors}")

        missing_methods_source = valid_html().replace(
            f'Methods\u6765\u6e90\u4e3a{PARAMETER_ITEMS[0]["methods_source"]}\uff1b',
            "Methods\u6765\u6e90\u88ab\u7701\u7565\uff1b",
            1,
        )
        html_path.write_text(missing_methods_source, encoding="utf-8")
        source_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("source-check must include the manifest Methods source" in error for error in source_errors):
            raise AssertionError(f"Methods-source negative test failed: {source_errors}")

        missing_explanation_part = valid_html().replace(
            '<div data-evidence-part="meaning-impact"><strong>\u8fd9\u610f\u5473\u7740\u4ec0\u4e48\uff1a</strong>\u8be5\u8bbe\u7f6e\u4f1a\u5f71\u54cd\u5206\u6790\u7ed3\u679c\u7684\u89e3\u91ca\uff1b\u590d\u73b0\u65f6\u5e94\u6309\u539f\u6587\u6267\u884c\uff0c\u82e5\u4fe1\u606f\u7f3a\u5931\u5219\u8bf4\u660e\u65e0\u6cd5\u5b8c\u5168\u590d\u73b0\uff0c\u4f46\u4e0d\u636e\u6b64\u5355\u72ec\u5426\u5b9a\u7ed3\u679c\u3002</div>',
            "",
            1,
        )
        html_path.write_text(missing_explanation_part, encoding="utf-8")
        explanation_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("evidence explanation parts mismatch" in error for error in explanation_errors):
            raise AssertionError(
                f"Evidence-explanation negative test failed: {explanation_errors}"
            )

        chinese_status = valid_html().replace(
            '<div data-evidence-part="author-statement">',
            '<div data-evidence-part="author-statement">\u672a\u62a5\u544a\uff1a',
            1,
        )
        html_path.write_text(chinese_status, encoding="utf-8")
        chinese_status_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any(
            "do not expose evidence-state prefixes" in error
            for error in chinese_status_errors
        ):
            raise AssertionError(
                f"Chinese-status negative test failed: {chinese_status_errors}"
            )

        duplicate_manifest = json.loads(json.dumps(valid_manifest))
        duplicate_manifest["panels"].append(
            {
                "id": "fig-1b",
                "label": "Figure 1B",
                "figure_id": "fig-1",
                "kind": "main",
                "source": "p1",
            }
        )
        manifest_path.write_text(json.dumps(duplicate_manifest), encoding="utf-8")
        html_path.write_text(valid_html(panel_card("fig-1b")), encoding="utf-8")
        duplicate_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("exact boilerplate reused" in error for error in duplicate_errors):
            raise AssertionError(f"Boilerplate negative test failed: {duplicate_errors}")

        manifest_path.write_text(json.dumps(valid_manifest), encoding="utf-8")
        html_path.write_text(valid_html(), encoding="utf-8")
        wrong_inventory = valid_ledger().replace(
            '"main_figures": [\n    "fig-1"\n  ]', '"main_figures": []', 1
        )
        ledger_path.write_text(wrong_inventory, encoding="utf-8")
        ledger_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("workload-inventory/main_figures mismatch" in error for error in ledger_errors):
            raise AssertionError(f"Workload-inventory negative test failed: {ledger_errors}")

        ledger_path.write_text(valid_ledger() + "\nEstimated time: 3 days\n", encoding="utf-8")
        estimate_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("forbidden workload estimate" in error for error in estimate_errors):
            raise AssertionError(f"Workload-estimate negative test failed: {estimate_errors}")

        ledger_path.write_text("# Ledger without inventory\n", encoding="utf-8")
        missing_ledger_errors = validate_report(manifest_path, html_path, ledger_path)
        if not any("exactly one workload-inventory" in error for error in missing_ledger_errors):
            raise AssertionError(
                f"Missing workload inventory negative test failed: {missing_ledger_errors}"
            )

    print("clinical validate_report.py self-test passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
