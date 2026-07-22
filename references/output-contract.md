# Output Contract

## Final Files

Create only:

```text
<paper-short-name>_精读结果/
├── 01_临床论文精读报告.html
└── 02_研究方法与工作量台账.md
```

Do not keep a final figure directory. Temporary figure extraction is allowed during work.

## HTML Structure

Use UTF-8, inline CSS, no external fonts/scripts/styles, table of contents, anchors, return-to-top navigation, print-friendly layout, and responsive figures/tables. Embed all main and supplementary images as data URIs before delivery.

Use restrained status colors:

- green: directly supported fact;
- blue: teaching explanation;
- yellow: caution/incomplete information;
- red: methodological risk/overclaiming;
- gray: NR, Unclear, or Unverified.

Required sections:

1. paper identity and material completeness;
2. plain-language research overview;
3. scientific question;
4. study logic and total workflow;
5. cohort and time axis;
6. variables and data handling;
7. methods, software, parameters, thresholds;
8. main figures panel by panel;
9. main tables;
10. supplementary materials;
11. Results evidence chain;
12. Discussion argument map;
13. valuable Discussion references;
14. real versus packaging-only innovation;
15. unresolved issues and method improvements;
16. qualitative conclusion.

## Markdown Ledger

Create these sections:

### Author Work Inventory

| Order | Task | Data input | Method | Parameter/threshold | Figure/table output | Core/decorative |
|---|---|---|---|---|---|---|

### Method and Parameter Ledger

| Method | Purpose | Software/package | Version/function | Parameter | Threshold | Threshold source | Evidence state | Source location |
|---|---|---|---|---|---|---|---|---|

### Cohort and Variable Ledger

Summarize sources, eligibility, sample/events, time windows, exposures, outcomes, covariates, missingness, and validation cohorts.

### Figure and Supplement Ledger

| ID | Type | Panels | Question | Method | Main result | Core? |
|---|---|---:|---|---|---|---|

### Whole-paper Workload

Estimate ranges for a proficient independent researcher, not false-precision point estimates.

| Stage | Author work | Estimated person-day range | Difficulty | Main obstacle |
|---|---|---:|---|---|

Cover access, cohort construction, variables, cleaning, descriptive analysis, primary models, ML/causal work, subgroup/sensitivity analysis, validation, figures/tables, result checking, and Methods/Results writing.

Summarize datasets, cohorts, sample/events, variables, models, subgroup/sensitivity analyses, main/supplement figures/tables, core versus decorative workload, full reproduction time, core-result reproduction time, largest obstacle, likely delay, and feasibility within three months. State assumptions and distinguish reported work, estimated work, and unknowable work.

## Completion Checklist

- HTML opens offline and has no external asset dependency.
- All images are embedded and visually checked against the source PDF.
- Every main/supplement figure and table is accounted for.
- Teaching is embedded where methods/results first appear.
- Parameters/thresholds have a source or `NR`.
- Facts precede consistency checks and evaluation.
- Discussion and key citations are analyzed.
- Unverified citations are marked `Unverified`.
- No research topics or numeric scores are produced.
- Real and packaging-only innovation are separated.
- Time is estimated only for the whole paper.
- No unreported information is fabricated.

