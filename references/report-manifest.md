# Clinical Report Manifest and Structured HTML Contract

Create a temporary UTF-8 JSON manifest after source inventory and before drafting. Use stable lowercase ASCII IDs. Delete the manifest and temporary whole-figure images after the two final deliverables pass validation.

Build the manifest from a first pass over the rendered paper and supplement, not from a draft report. Record source-derived counts for main figures, panels, tables, supplementary items, Methods subsections, conclusion-bearing Results units, and Discussion paragraphs/argument units in the Markdown ledger. After drafting, reopen the rendered sources and perform a second source-first coverage pass without using the manifest as the checklist. Reconcile every source item against both manifest and report before validation.

## Manifest Schema

```json
{
  "study_profile": {
    "design": "retrospective-cohort",
    "data_source": "MIMIC-IV 2.2",
    "tags": ["mimic-eicu", "survival", "prediction-ml"],
    "source": "Methods: Data source and study design"
  },
  "figures": [
    {"id": "fig-1", "label": "Figure 1", "kind": "main", "source": "page 6; legend"}
  ],
  "panels": [
    {"id": "fig-1a", "label": "Figure 1A", "figure_id": "fig-1", "kind": "main", "source": "page 6"}
  ],
  "texts": [
    {"id": "abstract", "label": "Abstract", "kind": "abstract", "source": "page 1; Abstract"},
    {"id": "result-fig-1-1", "label": "Results linked to Figure 1", "kind": "result", "figure_id": "fig-1", "source": "page 5; Results paragraph 2"},
    {"id": "discussion-1", "label": "Discussion unit 1", "kind": "discussion", "source": "page 12; Discussion paragraph 1"},
    {"id": "conclusion", "label": "Formal conclusion", "kind": "conclusion", "source": "page 14; Conclusion"}
  ],
  "tables": [
    {"id": "table-1", "label": "Table 1", "kind": "main", "source": "page 7"}
  ],
  "methods": [
    {
      "id": "method-primary-model",
      "name": "Primary outcome model",
      "source": "Methods: Statistical analysis",
      "parameter_items": [
        {"id": "primary-model-time-zero", "name": "time zero", "category": "time-axis-window", "source": "Methods: Study population", "state": "Reported"},
        {"id": "primary-model-adjustment", "name": "adjustment set", "category": "model-specification", "source": "Methods: Statistical analysis", "state": "Reported"},
        {"id": "primary-model-missingness", "name": "missing-data rule", "category": "missing-data", "source": "Methods: Statistical analysis", "state": "NR"}
      ]
    }
  ]
}
```

Inventory every numbered main and supplementary figure; every labeled or visually distinct panel with its `figure_id`; every main and supplementary table; and every operation that constructs the cohort, fixes time zero/windows, defines variables, handles missingness, transforms data, selects predictors, estimates effects, predicts outcomes, validates results, or tests robustness.

For every method, inventory each reported or required-to-reproduce eligibility rule, exclusion threshold, time window, variable definition, code/ITEMID, aggregation/deduplication rule, missing-data decision, software version, function option, model term, adjustment variable, hyperparameter, cutoff, seed, validation setting, or sensitivity-analysis setting as a separate `parameter_items` entry. If a necessary setting is absent, create a specific `NR` item; never leave the list empty.

Set `study_profile.tags` from the actual paper. Allowed tags are `observational`, `mimic-eicu`, `prediction-ml`, `causal-inference`, `survival`, `diagnostic`, `longitudinal`, `rct`, and `meta-analysis`. The profile drives required parameter categories; a required but inapplicable or unreported setting still needs a specific `NR` item explaining why.

Required categories for every clinical paper: `cohort-eligibility`, `time-axis-window`, `variable-definition`, `missing-data`, `software-version`, `model-specification`, and `validation-sensitivity`.

Additional categories by tag:

- `mimic-eicu`: `database-version`, `identifier-join`, `code-itemid`, `deduplication`, `measurement-aggregation`;
- `prediction-ml`: `target-horizon`, `data-split`, `preprocessing-feature-selection`, `hyperparameter-tuning`, `discrimination-calibration`;
- `causal-inference`: `estimand-strategy`, `confounder-adjustment`, `propensity-balance-overlap`, `censoring`;
- `survival`: `time-origin-censoring`, `proportional-hazards-competing-risk`;
- `diagnostic`: `index-reference-threshold`, `sensitivity-specificity`;
- `longitudinal`: `repeated-measure-correlation`, `followup-missingness`;
- `rct`: `randomization-concealment`, `blinding-adherence`, `intention-to-treat`;
- `meta-analysis`: `search-selection`, `risk-of-bias`, `heterogeneity-model`, `publication-bias-certainty`.

Inventory source text as follows:

- exactly one `abstract` unit containing the complete Abstract;
- every conclusion-bearing Results paragraph or stable Results unit as `result`;
- the complete Discussion in paragraph-level or stable argument units as `discussion`;
- exactly one `conclusion` unit containing the formal Conclusion or the paper's explicit concluding passage when no separate section exists.

Assign `figure_id` to Results text directly describing or citing a figure. Every main figure must have at least one mapped Results unit. If no dedicated Results prose exists, create an explicit `NR` unit instead of inventing text.

## Figure Groups

Create exactly one top-level card per numbered figure:

```html
<section class="figure-group" data-figure-id="fig-1" data-layout="figure-left-text-right">
  <div class="figure-reader">
    <div class="figure-visual">
      <img src="temporary/fig-1.png" alt="Complete Figure 1" data-image-role="complete-figure">
    </div>
    <div class="figure-commentary">
      <div data-field="figure-role">...</div>
      <div data-field="panel-inventory">...</div>
      <!-- mapped Results text cards and panel cards -->
      <div data-field="integrated-conclusion">...</div>
      <div data-field="clinical-meaning">...</div>
      <div data-field="evidence-boundary">...</div>
      <div data-field="logic-connection">...</div>
    </div>
  </div>
</section>
```

Embed exactly one visible, readable whole-figure image. The source must exist during validation and be embedded during finalization. Do not create or embed panel crops, repeated thumbnails, CSS background images, SVG/object/canvas substitutes, hidden images, or images outside figure groups.

Mapped Results text cards and panel cards must be direct child cards of their declared figure group. Ordinary layout `<div>` elements may surround them, but cards must not be nested in another card or inside a `data-field`. Preserve manifest order.

## Panel Cards

Create one panel card per manifest panel inside its parent figure group. It must contain no image:

```html
<section class="panel-card" data-panel-id="fig-1a">
  <h4>Figure 1A</h4>
  <div data-field="visual-evidence">...</div>
  <div data-field="clinical-question">...</div>
  <div data-field="cohort-time-axis">...</div>
  <div data-field="how-to-read">...</div>
  <div data-field="reported-method">...</div>
  <div data-field="direct-result">...</div>
  <div data-field="effect-clinical-meaning">...</div>
  <div data-field="article-specific-teaching">...</div>
  <div data-field="bias-limitations">...</div>
  <div data-field="logic-connection">...</div>
  <div data-field="reproduction-needs">...</div>
</section>
```

Explain the actual visual encoding; clinical question; cohort, sample/events, analysis unit, time zero and windows; reading order; reported method/software/parameters/thresholds; direct result; effect estimate and uncertainty; clinical meaning; paper-specific teaching; bias and inference boundary; connection to adjacent analyses; and concrete reproduction needs.

Distinguish direct observation, model-supported inference, author claim, and evidence-permitted conclusion. Use a specific `NR: ...` when information is missing. Do not paste generic chart tutorials or lightly reword reusable teaching/limitation paragraphs.

## Bilingual Text Cards

Create one card for every manifest text unit. Put exact original text before its faithful Chinese translation and keep teaching/evaluation separate:

```html
<section class="text-card" data-text-id="result-fig-1-1">
  <div data-field="source-locator">Reported: page 5; Results paragraph 2</div>
  <div class="original" data-field="original">...</div>
  <div class="translation" data-field="translation">...</div>
  <div data-field="conclusion">...</div>
  <div data-field="evidence-source">...</div>
  <div data-field="effect-clinical-meaning">...</div>
  <div data-field="interpretation-boundary">...</div>
</section>
```

Required kind-specific fields:

- `abstract`: `plain-language-meaning`, `claims-evidence-map`.
- `result`: `conclusion`, `evidence-source`, `effect-clinical-meaning`, `interpretation-boundary`.
- `discussion`: `author-argument`, `evidence-link`, `clinical-implication`, `citations-critique`.
- `conclusion`: `supported-conclusion`, `clinical-applicability`, `evidence-boundary`.

For `abstract`, `discussion`, and `conclusion`, add class `bilingual` and place original and translation/interpretation columns in a descendant `bilingual-grid`. A figure-mapped `result` card remains vertically stacked in the figure's right column.

Transcribe the paper rather than paraphrasing it. Translate the complete unit, preserving hedges, negation, effect direction, causal or predictive wording, event counts, effect sizes, confidence intervals, P values, units, thresholds, abbreviations, and citation markers. Do not translate association as causation or statistical significance as clinical usefulness.

Each required field must occur exactly once and remain visible. Original and translation must not be identical. Use a specific `NR` or `Unclear` statement when text is absent or unreadable.

## Method Cards

Create exactly one card per method:

```html
<section class="method-card" data-method-id="method-primary-model">
  <h4>Primary outcome model</h4>
  <div data-field="role">...</div>
  <div data-field="design-input">...</div>
  <div data-field="eligibility-time-zero">...</div>
  <div data-field="variable-operationalization">...</div>
  <div data-field="operation-chain">...</div>
  <div data-field="model-specification">...</div>
  <div data-field="software">...</div>
  <div data-field="parameters-thresholds">
    <div data-parameter-id="primary-model-time-zero">Reported: ...</div>
    <div data-parameter-id="primary-model-adjustment">Reported: ...</div>
    <div data-parameter-id="primary-model-missingness">NR: ...</div>
  </div>
  <div data-field="missing-data">...</div>
  <div data-field="assumptions-diagnostics">...</div>
  <div data-field="validation-sensitivity">...</div>
  <div data-field="output-result">...</div>
  <div data-field="customary-context">...</div>
  <div data-field="missing-risks">...</div>
  <div data-field="reproduction-steps">...</div>
</section>
```

Every parameter item must occur exactly once, visibly, in manifest order inside `parameters-thresholds`, start with its manifest evidence state, and state the paper value, source, meaning, effect of changing it, customary context, and reproduction decision.

State the method's role; design/input and analysis unit; eligibility, time zero and windows; operational definitions/codes; ordered operation chain; exact model, adjustment set, estimand or prediction target; software/package/function/version; missingness; assumptions/diagnostics; validation and sensitivity analyses; output; customary context; missing details and consequences; and concrete reproduction steps.

For MIMIC/eICU, include the reported database version, identifiers, tables, fields, ITEMIDs/codes, joins, first-stay/deduplication logic, SQL/cohort logic, measurement windows, aggregation, units and outlier handling. For prediction, include target, prediction time, feature window, horizon, split, preprocessing, feature selection, tuning, calibration and external validation. For causal analysis, include treatment strategies, comparator, estimand, time zero, confounder rationale, propensity implementation, balance/overlap and censoring. Apply only what the paper actually did.

## Table Cards

Create one card per table with `data-table-id`. Required fields are `question`, `structure`, `cohort-time-axis`, `reported-method`, `key-results`, `effect-interpretation`, `clinical-meaning`, `bias-limitations`, `logic-connection`, and `reproduction-needs`. Explain rows, columns, groups/models, crude versus adjusted estimates, sample/events, missingness, negative or unstable findings, clinical meaning, and relation to prose/figures.

## Validation

Run:

```text
python scripts/validate_report.py <manifest.json> <draft.html> --ledger <ledger.md>
python scripts/finalize_report.py <draft.html> <final.html> --manifest <manifest.json> --ledger <ledger.md>
```

Validation is a minimum completeness gate, not proof of scientific correctness or translation fidelity. After it passes, compare source/translation sentence by sentence and inspect desktop and narrow layouts, figure legibility, order, correspondence, and non-overlap.
