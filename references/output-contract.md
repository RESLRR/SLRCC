# Output Contract

## Final Files

Create only:

```text
<paper-short-name>_绮捐缁撴灉/
|-- 01_涓村簥璁烘枃绮捐鎶ュ憡.html
`-- 02_鐮旂┒鏂规硶涓庡伐浣滈噺鍙拌处.md
```

Do not keep a final figure directory. Temporary whole-figure extraction is allowed. Do not create panel-crop files.

## HTML Report

Use UTF-8, inline CSS, no external fonts/scripts/styles, a table of contents, anchors, return-to-top navigation, print-friendly layout, and responsive figures/tables. Embed all images as data URIs before delivery.

Use restrained semantic colors without status-code badges:

- green: directly supported facts explained with their source and meaning;
- blue: paper-specific teaching;
- yellow: incomplete reporting explained with checked locations and concrete consequence;
- red: methodological risk or overclaiming;
- gray: ambiguity or unverified material explained with its unresolved impact.

Required sections:

1. paper identity and material completeness;
2. research classification, plain-language overview and scientific question;
3. complete Abstract original text, Chinese translation, teaching and claims-to-evidence map;
4. study logic and total workflow;
5. cohort, eligibility, attrition and time axis;
6. variables, codes, windows, aggregation, outliers and missingness;
7. methods, software, models, parameters, thresholds and reproduction steps;
8. every main figure as a sticky-left reader with figure-linked Results original/translation and three-field panel explanations in the scrolling right column;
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
- Never show evidence-state codes or translated labels. For absent, unreadable, conflicting, derived, inferred, or unverified content, state what the paper says, where the evidence was checked, and what the limitation means.

### Evidence Explanation Cards

Render each method parameter as one compact card with three visibly named rows:

- `作者怎么做/文章写了什么` (`data-evidence-part="author-statement"`);
- `证据在哪里` (`data-evidence-part="source-check"`);
- `这意味着什么` (`data-evidence-part="meaning-impact"`).

Do not render status chips, abbreviations, evidence-state columns, or isolated labels such as 已报告/未报告/不明确/未验证/不适用. Use yellow or gray backgrounds only as subtle semantic styling around the full explanation, never as a replacement for it.

### Layout Rules

Use a two-column bilingual block for Abstract, Discussion and Conclusion: original on the left, Chinese translation and paper-specific interpretation on the right. Stack original before translation on narrow screens.

Use exactly one `figure-group` per numbered figure with `data-layout="figure-left-text-right"`:

- left: exactly one complete readable whole-figure image marked `data-image-role="complete-figure"`, sticky on desktop;
- right: every mapped Results passage as source locator, exact original paragraph, and complete Chinese translation, followed by A/B/C panel cards;
- each panel card contains only `panel-conclusion`, `method-used`, and `settings-parameters`;
- mobile: reset sticky positioning and stack the complete figure before commentary.
- source image: preserve the original whole figure without added overlay labels, arrows, boxes, highlights or numbered callouts;

Do not place images in panel cards or outside figure groups. Do not use panel crops, repeated figure copies, CSS backgrounds, SVG/object/canvas substitutes, hidden media, or visual annotations added by the report.

Use this layout baseline or an equivalent with the same behavior:

```css
.figure-reader { display:grid; grid-template-columns:minmax(0,1.1fr) minmax(320px,.9fr); gap:20px; align-items:start; }
.figure-visual { position:sticky; top:16px; }
.figure-visual img { display:block; width:100%; height:auto; object-fit:contain; }
.figure-commentary { display:grid; gap:12px; align-content:start; }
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

Do not force equal heights. Let the page scroll while the left image remains sticky. Do not create a fixed-height or internally scrollable commentary box, clip text, reduce font size, or repeat the image.

Panel cards must contain exactly three `data-field` elements: `panel-conclusion`, `method-used`, and `settings-parameters`. Do not add a generic chart-reading tutorial, bias essay, clinical extrapolation, logic-chain commentary or reproduction instructions.

Section 7 contains one complete method card per manifest method. Figure sections contain one sticky whole-figure image and a right column with mapped Results original/translation followed by panel cards. Text and table sections follow `report-manifest.md` exactly.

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

| Method | Parameter item | What the authors did/wrote | Methods and supplement evidence | Figure-legend evidence | Meaning for interpretation | Reproduction consequence/decision |
|---|---|---|---|---|---|---|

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
- Every labeled or visually distinct panel has exactly `panel-conclusion`, `method-used`, and `settings-parameters`, with no extra panel fields.
- Every figure-linked Results unit appears as its source locator, exact original paragraph and complete Chinese translation at the top of the figure commentary column, before every panel card.
- Every numbered figure has exactly one complete embedded image; panel cards and nonfigure areas contain no images.
- Whole-figure images preserve the source figure without report-added overlays or callouts.
- Every method parameter records separate Methods and figure-legend states internally, while the visible report provides `author-statement`, `source-check`, and `meaning-impact` and preserves conflicts.
- Eligibility, time zero/windows, variable definitions, missingness, model specification, validation and sensitivity analysis are audited.
- Facts precede consistency checks and evaluation.
- Discussion citations state the sources searched, what was verified, what remains unchecked, and how that affects the critique; no visible `Unverified` badge is used.
- No research topics, numeric scores or workload-time estimates are produced.
- Real and packaging-only innovation are separated.
- HTML opens offline and has no external assets.
- Desktop and narrow layouts were visually inspected for legibility, order and overlap.
- The manifest was created before drafting; a second source-first pass reconciled all figures, panels, tables, Methods subsections, conclusion-bearing Results units and Discussion units.
- `validate_report.py` passed and `finalize_report.py` revalidated before embedding.
- The Markdown workload inventory exactly matches the manifest and contains no time, difficulty, cost or feasibility estimates.
- No reader-facing `Reported`, `NR`, `Unclear`, `Unverified`, `N/A`, or translated status labels remain in HTML or Markdown.
- No unreported information is fabricated.
