# Output Contract

## Final Files

Create only:

```text
<paper-short-name>_精读结果/
|-- 01_临床论文精读报告.html
`-- 02_研究方法与工作量台账.md
```

Do not keep a final figure directory. Temporary whole-figure extraction is allowed. Do not create panel-crop files.

## HTML Report

Use UTF-8, inline CSS, no external fonts/scripts/styles, a table of contents, anchors, return-to-top navigation, print-friendly layout, and responsive figures/tables. Embed all images as data URIs before delivery.

Use restrained status colors:

- green: directly supported fact;
- blue: paper-specific teaching;
- yellow: caution or incomplete reporting;
- red: methodological risk or overclaiming;
- gray: `NR`, `Unclear`, or `Unverified`.

Required sections:

1. paper identity and material completeness;
2. research classification, plain-language overview and scientific question;
3. complete Abstract original text, Chinese translation, teaching and claims-to-evidence map;
4. study logic and total workflow;
5. cohort, eligibility, attrition and time axis;
6. variables, codes, windows, aggregation, outliers and missingness;
7. methods, software, models, parameters, thresholds and reproduction steps;
8. every main figure as a balanced whole-figure reader with a two-field explanation for every panel and mapped Results bilingual text below;
9. every main table;
10. conclusion-bearing Results units not mapped to a figure;
11. every supplementary figure, panel and table;
12. complete Discussion in bilingual argument units with valuable citations;
13. formal Conclusion original text, translation, clinical applicability and evidence boundary;
14. Results evidence chain and conclusion audit;
15. real versus packaging-only innovation;
16. unresolved issues, method improvements and qualitative conclusion.

### Bilingual Text Rules

- Transcribe exact original text from the provided paper and attach page/section/paragraph locators.
- Preserve source order, headings, citation markers, sample/events, effect sizes, confidence intervals, P values, units, thresholds, abbreviations, negation and uncertainty.
- Translate every required unit completely. Do not replace original text with a paraphrase, omit difficult sentences, strengthen association into causation, or turn model performance into clinical usefulness.
- Separate original, translation, teaching and evaluation visually.
- Cover the complete Abstract and Discussion, every conclusion-bearing Results unit, and the formal Conclusion or explicit concluding passage.
- Use specific `NR` or `Unclear` statements when source text is absent or unreadable.

### Layout Rules

Use a two-column bilingual block for Abstract, Discussion and Conclusion: original on the left, Chinese translation and paper-specific interpretation on the right. Stack original before translation on narrow screens.

Use exactly one `figure-group` per numbered figure with `data-layout="figure-left-text-right"` and two tiers:

- left: exactly one complete readable whole-figure image marked `data-image-role="complete-figure"`;
- right: compact A/B/C panel cards in order; each card contains only `how-to-read` and `panel-conclusion`;
- below both columns: mapped Results original text and translation in a full-width `figure-source-text` bilingual block;
- mobile: stack the complete figure, panel cards and source text in that order.

Do not place images in panel cards or outside figure groups. Do not use panel crops, repeated figure copies, CSS backgrounds, SVG/object/canvas substitutes or hidden media.

Use this layout baseline or an equivalent with the same behavior:

```css
.figure-reader { display:grid; grid-template-columns:minmax(0,1.1fr) minmax(320px,.9fr); gap:20px; align-items:start; }
.figure-visual { position:sticky; top:16px; }
.figure-visual img { display:block; width:100%; height:auto; object-fit:contain; }
.figure-commentary { display:grid; gap:12px; align-content:start; }
.figure-source-text { margin-top:18px; }
.bilingual-grid { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:16px; }
.original, .translation { min-width:0; overflow-wrap:anywhere; }
@media (max-width:900px) {
  .figure-reader, .bilingual-grid { grid-template-columns:1fr; }
  .figure-visual { position:static; }
}
@media print {
  .figure-reader, .bilingual-grid { display:block; }
  .figure-visual { position:static; }
}
```

Do not force the image and text to equal heights. Do not clip long text, use fixed-height or scrollable commentary boxes, reduce font size, or repeat the image. Moving the bilingual Results passage below the row and keeping panel cards concise is the balancing mechanism.

Panel cards must contain exactly two `data-field` elements. `how-to-read` explains the actual visual encoding and reading order; `panel-conclusion` gives the direct result and evidence-permitted conclusion. Put methods, software, parameters, thresholds, bias, clinical implications and reproduction details in their dedicated sections, not in panel cards.

Section 7 must contain one method card per manifest method. Each method must contain a non-empty, manifest-backed parameter-item list whose visible content includes both the Methods source and figure-legend source. Figure sections contain one figure card, its compact panel cards and the full-width mapped Results block. Text sections contain one bilingual text card per manifest unit. Table sections contain one table card per manifest table. Follow `report-manifest.md` exactly.

## Markdown Ledger

Immediately below the workload-inventory heading, include exactly one UTF-8 JSON comment with
manifest IDs in source order. This comment is temporary metadata inside the final Markdown and
does not replace the visible counts or analysis list:

```html
<!-- workload-inventory:
{
  "main_figures": ["fig-1"],
  "main_panels": {"fig-1": ["fig-1a", "fig-1b"]},
  "main_tables": ["table-1"],
  "supplementary_figures": ["fig-s1"],
  "supplementary_tables": ["table-s1"],
  "analysis_items": ["method-cohort", "method-primary-model"]
}
-->
```

List every main figure as a key in `main_panels`, including figures with zero panels. Do not put
supplementary panels in the inventory. Use method IDs for `analysis_items`; explain repeated
applications and output locations in the visible analysis-item list.

### Analysis-Flow Ledger

| Order | Analysis purpose | Input/cohort | Time window | Method/model | Adjustment/decision | Output | Next step | Evidence location |
|---|---|---|---|---|---|---|---|---|

### Method and Parameter Ledger

| Method | Parameter item | Paper value | Software/version/function | Methods source | Figure-legend source | Meaning/effect of change | Threshold source | Evidence state | Reproduction decision |
|---|---|---|---|---|---|---|---|---|---|

### Cohort and Variable Ledger

Summarize sources, database/version, eligibility, attrition, sample/events, time zero/windows, exposures, outcomes, covariates, codes/fields/ITEMIDs, aggregation, deduplication, missingness and development/validation cohorts.

### Figure, Panel, Table, and Analysis Inventory

Report only:

- main-figure count;
- panel count for each main figure and total main-figure panels;
- main-table count;
- supplementary-figure count;
- supplementary-table count;
- distinct analysis-item list in study-chain order, with repeated applications and output locations.

Do not estimate time, person-days, personnel, compute cost, difficulty, user capability or feasibility.

## Completion Checklist

- The complete Abstract and Discussion, every conclusion-bearing Results unit and the formal/explicit Conclusion are present as original text plus Chinese translation.
- Every figure-linked Results unit is inside the correct figure group.
- Every labeled or visually distinct panel has exactly `how-to-read` and `panel-conclusion`, with no extra panel fields.
- Every figure-linked Results unit is a full-width bilingual block below the figure comparison row, not in the image/panel row.
- Every numbered figure has exactly one complete embedded image; panel cards and nonfigure areas contain no images.
- Every method parameter records a Methods source and a figure-legend source or a specific `NR`, and source conflicts remain visible.
- Eligibility, time zero/windows, variable definitions, missingness, model specification, validation and sensitivity analysis are audited.
- Facts precede consistency checks and evaluation.
- Discussion citations are verified when possible and otherwise marked `Unverified`.
- No research topics, numeric scores or workload-time estimates are produced.
- Real and packaging-only innovation are separated.
- HTML opens offline and has no external assets.
- Desktop and narrow layouts were visually inspected for legibility, order and overlap.
- The manifest was created before drafting; a second source-first pass reconciled all figures, panels, tables, Methods subsections, conclusion-bearing Results units and Discussion units.
- `validate_report.py` passed and `finalize_report.py` revalidated before embedding.
- The Markdown workload inventory exactly matches the manifest and contains no time, difficulty, cost or feasibility estimates.
- No unreported information is fabricated.
