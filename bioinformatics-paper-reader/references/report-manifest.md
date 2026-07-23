# Report Manifest and Structured HTML Contract

Create a temporary UTF-8 JSON manifest after source inventory and before writing the report. Use stable lowercase ASCII IDs. Delete the manifest and temporary whole-figure images after the two final deliverables pass validation.

Build the manifest from a first pass over the rendered source, not from a draft report. Record source-derived counts for main figures, panels, main tables, supplementary figures/tables, Methods subsections, conclusion-bearing Results units, and Discussion paragraphs/argument units in the Markdown ledger. After drafting, perform a second independent pass over the rendered paper and supplement without using the manifest as the checklist; reconcile every source item against the manifest and report before validation. This two-pass source audit is mandatory because the validator can verify internal coverage but cannot discover an item omitted from both the manifest and report.

## Manifest Schema

```json
{
  "figures": [
    {
      "id": "fig-1",
      "label": "Figure 1",
      "kind": "main",
      "source": "page 6; figure legend"
    }
  ],
  "panels": [
    {
      "id": "fig-1a",
      "label": "Figure 1A",
      "figure_id": "fig-1",
      "kind": "main",
      "source": "page 6; Results paragraph 2"
    }
  ],
  "texts": [
    {
      "id": "abstract",
      "label": "Abstract",
      "kind": "abstract",
      "source": "page 1; Abstract"
    },
    {
      "id": "result-fig-1-1",
      "label": "Results linked to Figure 1, unit 1",
      "kind": "result",
      "figure_id": "fig-1",
      "source": "page 5; Results paragraph 2"
    },
    {
      "id": "discussion-1",
      "label": "Discussion unit 1",
      "kind": "discussion",
      "source": "page 12; Discussion paragraph 1"
    },
    {
      "id": "conclusion",
      "label": "Formal conclusion",
      "kind": "conclusion",
      "source": "page 14; Conclusion"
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
      "source": "Methods: Differential analysis; code file if available",
      "parameter_items": [
        {
          "id": "de-adjusted-p",
          "name": "adjusted P-value threshold",
          "source": "Methods: Differential analysis",
          "state": "Reported"
        },
        {
          "id": "de-logfc",
          "name": "absolute log2 fold-change threshold",
          "source": "Methods: Differential analysis",
          "state": "Reported"
        }
      ]
    }
  ]
}
```

Inventory every numbered main and supplementary figure. Inventory every labeled or visually distinct panel separately and assign its `figure_id`; never put multiple panels in one entry. Inventory every main and supplementary table. Inventory each distinct analysis method that materially transforms, filters, models, tests, validates, or interprets data. For every method, inventory each reported or required-to-reproduce parameter, threshold, QC decision, software version, function option, seed, iteration setting, or model setting as a separate `parameter_items` entry. When a necessary setting is not reported, create a specific `NR` item naming that setting; never leave the list empty.

Inventory source text as follows:

- exactly one `abstract` unit containing the complete Abstract;
- every conclusion-bearing Results paragraph or stable Results unit as `result`, preserving source order;
- every Discussion paragraph or stable argument unit as `discussion`, covering the complete Discussion without omission;
- exactly one `conclusion` unit containing the formal Conclusion, or the paper's explicit concluding passage when no separate section exists.

Assign `figure_id` to each Results text unit directly describing or citing a figure. Keep a Results unit without `figure_id` only when it is genuinely not attributable to one figure. Every main figure must have at least one mapped Results unit; if no dedicated prose exists, create an explicit `NR` result unit rather than inventing text.

## Figure Groups

Create exactly one element with `data-figure-id="<manifest-id>"` for each figure. It must have `data-layout="figure-left-text-right"`, contain exactly one complete `<img>`, and contain all of its panel cards and mapped Results text cards.

```html
<section class="figure-group" data-figure-id="fig-1" data-layout="figure-left-text-right">
  <div class="figure-reader">
    <div class="figure-visual">
      <img src="temporary/fig-1.png" alt="Complete Figure 1" data-image-role="complete-figure">
    </div>
    <div class="figure-commentary">
      <div data-field="figure-role">...</div>
      <div data-field="panel-inventory">...</div>
      <!-- mapped result text cards and panel cards appear here -->
      <div data-field="integrated-conclusion">...</div>
      <div data-field="evidence-boundary">...</div>
      <div data-field="logic-connection">...</div>
    </div>
  </div>
</section>
```

The complete figure must remain readable and may support offline click-to-enlarge. The image source must exist during validation and be embedded during finalization. Do not hide it or add panel crops, panel thumbnails, CSS background images, SVG/object/canvas substitutes, a second `<img>`, images outside figure groups, or repeated copies of the figure.

Figure groups must be top-level cards. Panel cards and mapped Results text cards must be direct child cards of their declared figure group; they may sit inside ordinary layout `<div>` elements but not inside another card or a `data-field`. Keep panels and mapped Results units in manifest order.

## Panel Cards

Create exactly one element with `data-panel-id="<manifest-id>"` for each panel and nest it inside the correct figure group. Never reuse an ID and never place an `<img>` inside a panel card.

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

- `visual-evidence`: identify actual axes, legends, colors, shapes, groups, annotations, uncertainty, statistical marks, and visible comparison. State unreadable elements as `Unclear`.
- `purpose`: state the one question this panel answers and why it appears here.
- `data-unit`: state the dataset, groups, input, sample size if reported, and actual analysis unit.
- `how-to-read`: teach the user how to read this actual panel in a concrete order; do not paste a generic chart tutorial.
- `reported-method`: state the method and only the software, function, version, threshold, or parameter relevant to this panel. Use a specific `NR` when missing.
- `direct-result`: report visible or numerical results before interpretation, including negative or unstable findings.
- `conclusion-meaning`: distinguish the authors' claim from the conclusion actually supported and explain its role in the scientific question.
- `article-specific-teaching`: teach the concepts needed for this panel, parameter effects, concrete operation, common interpretation traps, and what it cannot establish.
- `limitations`: state panel-specific assumptions, uncertainty, alternative explanations, and overclaiming risk.
- `logic-connection`: explain what input came from the previous step and what this panel supplies to the next step.

Repeated methods may link to a full method card, but no panel field may be omitted. Do not use "same as above" alone. Every panel explanation must be individually written; exact or highly similar boilerplate is invalid.

## Bilingual Text Cards

Create exactly one element with `data-text-id="<manifest-id>"` for every source-text unit. Put the original source text before its Chinese translation and keep teaching/evaluation separate. A mapped Results text card must be nested inside its assigned figure group.

Common source fields:

```html
<section class="text-card" data-text-id="result-fig-1-1">
  <div data-field="source-locator">Reported: page 5; Results paragraph 2</div>
  <div class="original" data-field="original">...</div>
  <div class="translation" data-field="translation">...</div>
  <!-- kind-specific fields -->
</section>
```

For `abstract`, `discussion`, and `conclusion`, add class `bilingual` to the text card and wrap the original and translation/interpretation columns in a descendant with class `bilingual-grid`. A figure-mapped `result` card stays vertically stacked in the figure's right column and does not use the two-column wrapper.

Required kind-specific fields:

- `abstract`: `plain-language-meaning`, `claims-evidence-map`.
- `result`: `conclusion`, `evidence-source`, `interpretation-boundary`.
- `discussion`: `author-argument`, `evidence-link`, `citations-critique`.
- `conclusion`: `supported-conclusion`, `evidence-boundary`.

The `original` field must be a transcription of the paper, not a paraphrase or translation. The `translation` field must cover the full unit faithfully and preserve uncertainty, negation, effect direction, causal language, values, units, gene symbols, software, and citation markers. Use a specific `NR` or `Unclear` statement when the source is absent or unreadable.

Each required `data-field` must occur exactly once, remain visible, and contain its own content. Do not duplicate hidden fields to satisfy validation. Original and translation text must not be identical.

Cover the complete Abstract and Discussion. Do not cherry-pick Discussion sentences. Results units must cover every conclusion stated or supported in Results, including negative findings. The Conclusion card must not silently strengthen the paper's evidence.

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

Inside the `parameters` field, create exactly one visible descendant with `data-parameter-id="<parameter-item-id>"` for each manifest item, in manifest order. State the paper value, evidence state and source, meaning, effect of changing it, customary context, and concrete reproduction decision. Example:

```html
<div data-field="parameters">
  <div data-parameter-id="de-adjusted-p">Reported: adjusted P &lt; 0.05; source ...; meaning ...</div>
  <div data-parameter-id="de-logfc">Reported: |log2FC| &gt; 1; source ...; meaning ...</div>
</div>
```

Explain the actual role, input and analysis unit, ordered operation chain, software/package/function/version, every reported decision threshold and parameter, relevant customary settings, produced output and paper result, missing details and consequences, and concrete reproduction steps. Separate `Reported`, customary context, and reproduction examples. `NR` must name exactly what was not reported and why it matters.

## Table Cards

Create exactly one element with `data-table-id="<manifest-id>"` for each table. Required fields are `question`, `structure`, `data-unit`, `reported-method`, `key-results`, `interpretation`, `limitations`, and `logic-connection`. Explain rows, columns, models or groups, key values, negative findings, methods, thresholds, and connection to the text and figures.

## Validation

Run:

```text
python scripts/validate_report.py <manifest.json> <draft.html>
python scripts/finalize_report.py <draft.html> <final.html> --manifest <manifest.json>
```

Validation is a minimum completeness gate, not proof of scientific correctness or translation fidelity. After it passes, visually inspect desktop and narrow layouts, verify each whole figure against the source, and compare every original/translation pair sentence by sentence.
