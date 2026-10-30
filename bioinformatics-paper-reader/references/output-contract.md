# Output Contract

## Final Files

Create only:

```text
<paper-short-name>_生信精读结果/
|-- 01_生物信息学论文精读报告.html
`-- 02_分析流程参数与工作量台账.md
```

Do not keep a final figure directory. Temporary whole-figure extraction is allowed while drafting. Do not create panel-crop files.

## HTML Report

Use UTF-8, inline CSS, no external fonts/scripts/styles, a table of contents, anchors, return-to-top navigation, print-friendly layout, and responsive images and tables. Embed images as data URIs before delivery.

Use restrained semantic colors:

- green: directly supported fact;
- blue: paper-specific teaching;
- yellow: caution or incomplete reporting;
- red: methodological risk or overclaiming;
- gray: evidence-state explanation or unresolved material.

For this workflow, the validator permits the compact evidence-state prefixes used in method and parameter fields and the ledger. Keep them tied to a concrete source and consequence; do not use a status code as a substitute for an explanation.

Required sections:

1. paper identity and material completeness;
2. confirmed module map and full analysis chain;
3. scientific question and plain-language overview;
4. complete Abstract original text, Chinese translation, teaching, and claims-to-evidence map;
5. data sources, samples, and analysis units;
6. methods, software, functions, versions, parameters, thresholds, and reproduction steps;
7. every main figure as a whole-figure bilingual reader, with every panel explained inside it;
8. every main table;
9. unmapped conclusion-bearing Results text units, if any;
10. every supplementary figure, panel, and table;
11. complete Discussion in bilingual argument units with valuable citations;
12. formal Conclusion original text, translation, and evidence boundary;
13. Results evidence chain and conclusion audit;
14. real versus packaging-only innovation;
15. unresolved issues, method improvements, and reproducibility conclusion.

### Bilingual Text Rules

- Transcribe exact original text from the provided paper and attach a page/section/paragraph locator.
- Preserve source order, headings, citation markers, statistical symbols, thresholds, units, gene symbols, and uncertainty language.
- Translate every required unit completely and faithfully. Do not replace original text with a paraphrase, silently omit difficult sentences, or strengthen association into causation.
- Separate original text, Chinese translation, teaching, and evaluation visually. Translation is not evaluation.
- Cover the entire Abstract and Discussion. Cover every Results passage that states or supports a conclusion, plus the formal Conclusion when present.
- If text is unreadable or absent, use a specific `Unclear` or `NR` statement instead of invention.

### Layout Rules

Use a two-column bilingual block for Abstract, Discussion, and Conclusion: original text on the left; Chinese translation and paper-specific interpretation on the right. On narrow screens, stack original text before translation.

Use exactly one `figure-group` for each numbered figure with `data-layout="figure-left-text-right"`:

- left: exactly one complete, readable whole-figure image;
- right: mapped Results original text and translation, the figure role, A/B/C panel cards in order, integrated figure conclusion, evidence boundary, and logic connection;
- mobile: stack the complete figure above the right-column content.

Mark the one whole-figure image with `data-image-role="complete-figure"`. Do not embed any image inside a panel card or outside a figure group. Do not use CSS backgrounds, SVG/object/canvas substitutes, hidden images, or repeat the whole figure beside each panel. Use CSS enlargement or a link-to-enlarge interaction only if it remains fully offline and does not add a second image.

Use this layout baseline or an equivalent that preserves the same behavior:

```css
.figure-reader { display:grid; grid-template-columns:minmax(0,42%) minmax(0,58%); gap:20px; align-items:start; }
.figure-visual img { display:block; width:100%; height:auto; object-fit:contain; }
.bilingual-grid { display:grid; grid-template-columns:minmax(0,1fr) minmax(0,1fr); gap:16px; }
.original, .translation { min-width:0; overflow-wrap:anywhere; }
@media (max-width:900px) {
  .figure-reader, .bilingual-grid { grid-template-columns:1fr; }
}
@media print {
  .figure-reader, .bilingual-grid { display:block; }
}
```

Inside a figure's right column, stack the mapped Results original text, translation, and panel explanations vertically; do not squeeze them into additional narrow columns. For standalone Abstract, Discussion, and Conclusion units, use `bilingual-grid` with original left and translation/interpretation right.

Section 6 must contain one structured method card per distinct method in the temporary manifest. Figure sections must contain one figure card per manifest figure and one nested panel card per manifest panel. Source text sections must contain one structured text card per manifest text unit. Table sections must contain one structured table card per manifest table. Follow `report-manifest.md` exactly.

Within every method card, enumerate each reported or missing-to-reproduce parameter, threshold, QC rule, software version, function option, seed, iteration setting, and model setting with its own manifest-backed `data-parameter-id`. Do not compress several settings into an untraceable summary sentence.

## Markdown Ledger

Include:

### Data and Analysis-Unit Ledger

Track data sources, accessions, participants, samples, libraries, cells, spots, variants, molecular features, splits, overlaps, and validation datasets.

### Analysis-Flow Ledger

| Order | Analysis purpose | Input | Method | Filtering/decision | Output | Next step | Evidence location |
|---|---|---|---|---|---|---|---|

### Method and Parameter Ledger

| Analysis | Software/package/function/version | Parameter/threshold | Paper value | Meaning and effect of change | Customary context | Evidence state | Source | Reproduction risk |
|---|---|---|---|---|---|---|---|---|

### Figure, Panel, Table, and Analysis Inventory

Report only:

- main-figure count;
- panel count for each main figure and total main-figure panels;
- main-table count;
- supplementary-figure count;
- supplementary-table count;
- distinct analysis-item list in study-chain order, with repeated applications and output locations.

Do not add time, person-days, personnel, compute cost, difficulty, user capability, or feasibility estimates.

## Completion Checklist

- Module confirmation was obtained before full reading.
- All main and supplementary figures/tables are inventoried.
- The complete Abstract and Discussion, all conclusion-bearing Results units, and the formal Conclusion are present as source text plus Chinese translation.
- Every Results unit mapped to a figure appears inside the correct figure group.
- Every labeled or visually distinct figure panel has a separate explanation inside its parent figure group.
- Every numbered figure has exactly one complete embedded image; panel cards contain no images or crops.
- Teaching was generated from actual paper content, not a predefined chart or method list.
- Facts precede evaluation and carry evidence states.
- Important parameters have a source or `NR`.
- Every method has a non-empty parameter-item inventory, including specific `NR` entries for settings needed but not reported.
- Computational predictions are not called experimental validation.
- Discussion citations are verified when possible and otherwise marked `Unverified`.
- No research topics, numeric scores, or workload-time estimates are produced.
- HTML opens offline, contains embedded images, and has no external asset dependency.
- The desktop figure-left/text-right view and narrow stacked view were visually inspected and contain no overlap.
- The manifest was created before drafting, `validate_report.py` passed, and `finalize_report.py` revalidated it.
- A second source-first coverage pass reconciled every figure, panel, table, Methods subsection, conclusion-bearing Results unit, and Discussion unit against the manifest and report.
- Every manifest figure, panel, text unit, table, and method appears exactly once with every required structured field completed.
