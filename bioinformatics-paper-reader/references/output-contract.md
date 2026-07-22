# Output Contract

## Final Files

Create only:

```text
<paper-short-name>_生信精读结果/
|-- 01_生物信息学论文精读报告.html
`-- 02_分析流程参数与工作量台账.md
```

Do not keep a final figure directory. Temporary extraction is allowed while drafting.

## HTML Report

Use UTF-8, inline CSS, no external fonts/scripts/styles, a table of contents, anchors, return-to-top navigation, print-friendly layout, and responsive images and tables. Embed images as data URIs before delivery.

Use restrained status colors:

- green: directly supported fact;
- blue: paper-specific teaching;
- yellow: caution or incomplete reporting;
- red: methodological risk or overclaiming;
- gray: `NR`, `Unclear`, or `Unverified`.

Required sections:

1. paper identity and material completeness;
2. confirmed module map and full analysis chain;
3. scientific question and plain-language overview;
4. data sources, samples, and analysis units;
5. methods, software, functions, versions, parameters, and thresholds;
6. every main figure and every subfigure/panel in order;
7. every main table;
8. every supplementary figure, subfigure, and table;
9. Results evidence chain and conclusion audit;
10. Discussion argument map and valuable citations;
11. real versus packaging-only innovation;
12. unresolved issues, method improvements, and reproducibility conclusion.

Each figure must appear near its explanation. Each labeled or visually distinct subfigure must have its own heading and explanation.

Section 5 must contain one structured method card per distinct method in the temporary manifest. Do not replace these cards with a single compressed summary table. Figure and supplement sections must contain one structured panel card per manifest panel. Table sections must contain one structured table card per manifest table. Follow `report-manifest.md` exactly.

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
- Every labeled or visually distinct figure panel has a separate explanation.
- Teaching was generated from actual paper content, not a predefined chart or method list.
- Facts precede evaluation and carry evidence states.
- Important parameters have a source or `NR`.
- Computational predictions are not called experimental validation.
- Discussion citations are verified when possible and otherwise marked `Unverified`.
- No research topics, numeric scores, or workload-time estimates are produced.
- HTML opens offline, contains embedded images, and has no external asset dependency.
- The manifest was created before drafting, `validate_report.py` passed, and `finalize_report.py` revalidated it.
- Every manifest panel, table, and method appears exactly once with every required structured field completed.
- Complete figures and necessary panel crops were visually checked at readable resolution.
