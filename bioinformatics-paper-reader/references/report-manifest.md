# Report Manifest and Structured HTML Contract

Create a temporary UTF-8 JSON manifest after source inventory and before writing the report. Use stable lowercase ASCII IDs. Delete the manifest and temporary crops after the two final deliverables pass validation.

## Manifest Schema

```json
{
  "panels": [
    {
      "id": "fig-1a",
      "label": "Figure 1A",
      "kind": "main",
      "source": "page 6; Results paragraph 2"
    },
    {
      "id": "supp-fig-s1a",
      "label": "Supplementary Figure S1A",
      "kind": "supplementary",
      "source": "supplement page 3"
    }
  ],
  "tables": [
    {
      "id": "table-1",
      "label": "Table 1",
      "kind": "main",
      "source": "page 8"
    }
  ],
  "methods": [
    {
      "id": "method-differential-expression",
      "name": "Differential expression analysis",
      "source": "Methods: Differential analysis; code file if available"
    }
  ]
}
```

Inventory every labeled or visually distinct main and supplementary panel. A whole figure with one undivided visual is one panel. Never put multiple panels in one manifest entry. Inventory every main and supplementary table. Inventory each distinct analysis method that materially transforms, filters, models, tests, validates, or interprets data; do not limit the method list to named software.

## Panel Cards

Create exactly one element with `data-panel-id="<manifest-id>"` for each panel. Never reuse an ID. Put each required field in its own descendant element:

```html
<section class="panel-card" data-panel-id="fig-1a">
  <h4>Figure 1A</h4>
  <div data-field="visual-evidence">...</div>
  <div data-field="purpose">...</div>
  <div data-field="data-unit">...</div>
  <div data-field="how-to-read">...</div>
  <div data-field="reported-method">...</div>
  <div data-field="direct-result">...</div>
  <div data-field="conclusion-meaning">...</div>
  <div data-field="article-specific-teaching">...</div>
  <div data-field="limitations">...</div>
  <div data-field="logic-connection">...</div>
</section>
```

Field meanings:

- `visual-evidence`: identify the actual axes, legends, colors, shapes, groups, annotations, uncertainty, statistical marks, and visible comparison. State unreadable elements as `Unclear`.
- `purpose`: state the one question this panel answers and why it appears at this point.
- `data-unit`: state the actual dataset, group, input, sample size if reported, and analysis unit.
- `how-to-read`: teach the user how to read this actual panel in a concrete order; do not paste a generic chart tutorial.
- `reported-method`: state the method and only the software, function, version, threshold, or parameter relevant to this panel. Use `NR: ...` when missing.
- `direct-result`: report visible or numerical results before interpretation, including negative or unstable findings.
- `conclusion-meaning`: distinguish the authors' claim from the conclusion actually supported and explain its role in the scientific question.
- `article-specific-teaching`: teach the method/result concepts needed to understand this panel, parameter effects, common interpretation traps, and what the panel cannot establish.
- `limitations`: state panel-specific assumptions, uncertainty, alternative explanations, and overclaiming risk.
- `logic-connection`: explain what input came from the previous step and what this panel supplies to the next step.

Repeated methods may link to a full method card, but no panel field may be omitted. A link such as "same as above" alone is invalid.

Do not satisfy the fields by inserting a reusable paragraph template. The `purpose`, `how-to-read`, `direct-result`, `conclusion-meaning`, `article-specific-teaching`, `limitations`, and `logic-connection` text must be individually written for that panel and must not be an exact copy of another panel's field. Long complete sentences in `how-to-read`, `article-specific-teaching`, or `limitations` must not be copied across panels and then followed by a panel-specific suffix. Highly similar paragraphs are also invalid. Do not write meta-reporting phrases such as "this panel does not repeat the earlier tutorial" or "the same method family is used here" as a substitute for teaching. When two panels use the same method, teach the shared principle once in full, then directly explain the later panel's changed gene, dataset, group, parameter, visual pattern, negative finding, inference boundary, or substantive comparison with the earlier panel. Minimum text lengths are completeness floors, not word-count targets; generic padding is a validation failure.

## Method Cards

Create exactly one element with `data-method-id="<manifest-id>"` for each distinct method:

```html
<section class="method-card" data-method-id="method-differential-expression">
  <h4>Differential expression analysis</h4>
  <div data-field="role">...</div>
  <div data-field="input">...</div>
  <div data-field="operation-chain">...</div>
  <div data-field="software">...</div>
  <div data-field="parameters">...</div>
  <div data-field="customary-context">...</div>
  <div data-field="output-result">...</div>
  <div data-field="missing-risks">...</div>
  <div data-field="reproduction-steps">...</div>
</section>
```

Explain the actual role, input and analysis unit, ordered operation chain, software/package/function/version, every reported decision threshold and parameter, relevant customary settings, produced output and paper result, missing details and their consequences, and concrete reproduction steps. Separate `Reported`, customary context, and reproduction examples. `NR` must name exactly what was not reported and why it matters; a bare `NR` is invalid.

Each method card's `role`, `operation-chain`, `output-result`, `missing-risks`, and `reproduction-steps` must be method-specific rather than copied from another method card.

## Table Cards

Create exactly one element with `data-table-id="<manifest-id>"` for each table. Required fields are `question`, `structure`, `data-unit`, `reported-method`, `key-results`, `interpretation`, `limitations`, and `logic-connection`. Explain rows, columns, models or groups, key values, negative findings, methods, thresholds, and connection to the text and figures.

## Validation

Run:

```text
python scripts/validate_report.py <manifest.json> <draft.html>
python scripts/finalize_report.py <draft.html> <final.html> --manifest <manifest.json>
```

Validation is a minimum completeness gate, not proof of scientific correctness. After it passes, still visually inspect every embedded complete figure and panel crop for readable labels, axes, legends, correct ordering, and correct correspondence to the explanation.
