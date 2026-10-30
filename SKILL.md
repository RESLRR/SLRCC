---
name: biomedical-paper-reader
description: Deeply read, translate, teach, and audit biomedical research papers, especially clinical studies, MIMIC/eICU database analyses, observational cohorts, survival analyses, causal inference studies, diagnostic studies, prediction models, and clinical machine-learning papers. Use when the user provides a paper PDF, supplement, DOI, or article text and wants Abstract/Results/Discussion/Conclusion translation; a sticky whole-figure left and scrolling right-column reader with source text, Chinese translation, panel conclusions, methods, settings, and parameters; exact cohort, threshold, software, and model extraction cross-checked between Methods and figure legends; citation and reproducibility assessment; or a self-contained HTML report plus a Markdown methods/workload ledger. Route bioinformatics or wet-lab dominant papers to the appropriate separate workflow.
---

# Biomedical Paper Reader

Produce an evidence-grounded, beginner-friendly bilingual deep reader for a clinical paper. Extract facts before judgment, teach methods where they first appear, and generate one self-contained HTML report plus one Markdown methods/workload ledger.

## Shared workflow protocol

Read ../WORKFLOW_GUIDE.md conceptually as the common protocol for this run. Record workflow_kind=biomedical and schema_version=2 in the temporary run manifest. Use the same Inventory -> Extract -> Reconcile -> Audit -> Deliver gates as the bioinformatics workflow, while keeping this reader's clinical evidence explanations and field schema.

## Preflight route gate

Before loading the clinical references, do one short reconnaissance pass over the paper, supplement, figures, tables, code, and data links. Record the source inventory, the dominant design, the analysis unit, the one-sentence evidence chain, and any missing source. If the paper is clearly clinical or mixed clinical and the source set is sufficient, mark the route auto-confirmed and continue. Ask one focused routing question only when the paper is bioinformatics-dominant, a required source is missing, or the clinical/bioinformatics split would change the references loaded.

## Route the Paper

1. Treat the user's paper-type label as a prior, not ground truth.
2. Classify the main design, research aim, data source, and secondary method tags.
3. If the paper is dominated by bioinformatics, omics, or wet-lab experiments, report the mismatch and stop before applying clinical-specific judgments.
4. For clinical or mixed clinical papers, read all clinical references listed below.

## Read Required References

Read these files before analysis:

- `references/clinical-core.md`: scientific question, cohort, time axis, variables, and subtype routing.
- `references/methods-audit.md`: methods, software, parameters, thresholds, bias, and reporting-guideline checks.
- `references/figures-tables.md`: figure/table extraction, embedded teaching, and result interpretation.
- `references/report-manifest.md`: temporary completeness manifest and structured HTML card schema.
- `references/discussion-evidence.md`: Discussion argument map, key citations, innovation, unresolved issues, and improvements.
- `references/output-contract.md`: exact HTML and Markdown deliverables.

## Execute in Five Passes

### Pass 1: Inventory and Facts

- Inventory the main paper, supplementary methods, supplementary figures/tables, protocol, code, and corrections.
- Render or inspect PDF pages visually; do not rely on extracted text for figures or complex tables.
- Extract reported facts without evaluating study quality.
- Use evidence states only in the temporary manifest and validation logic. Never show `Reported`, `NR`, `Unclear`, `Unverified`, `N/A`, or Chinese equivalents as reader-facing badges, prefixes, table cells, or headings. Replace each status with the three-part evidence explanation defined in `references/clinical-core.md`.
- Transcribe the complete Abstract, every conclusion-bearing Results passage, the complete Discussion, and the formal Conclusion or explicit concluding passage. Preserve source order and page/section/paragraph locators before translating or evaluating.
- Extract method settings and parameter values independently from Methods, supplementary methods, and the applicable figure legend. Record `NR` only when a source should report the item but is silent; record `NotApplicable` when that source is not expected to report it. Reconcile the sources before drafting reader-facing prose.

### Pass 2: Consistency Check

Cross-check Abstract vs Results, Introduction vs Methods, Methods vs Results, prose vs figures/tables, main paper vs supplement, Results vs Discussion, and Conclusion vs the actual evidence.

### Pass 3: Methodological Evaluation

Only after facts are fixed, evaluate bias, confounding, temporality, leakage, overfitting, model assumptions, threshold choices, validation, overclaiming, real innovation, packaging-only innovation, unresolved questions, and method improvements.

### Pass 4: Source Text, Translation, and Whole Figures

- Follow the text-unit and figure-group contracts in `references/report-manifest.md`.
- Show the complete Abstract as original text and faithful Chinese translation, followed by paper-specific teaching and a claims-to-evidence map.
- Map each conclusion-bearing Results passage to its figure and put exact original text plus Chinese translation at the top of that figure's right column. Keep genuinely unmapped Results units in source order.
- Cover the complete Discussion in source order with original, translation, author argument, evidence link, clinical implication and valuable-citation critique.
- Show the formal Conclusion as original and translation. If absent, use the explicit concluding passage and label its source; never invent one.
- Translate meaning without removing hedges, negation, uncertainty, effect direction, causal/predictive wording, estimates, intervals, P values, units or citation markers.
- Embed exactly one unmodified complete image per numbered figure. Do not add overlay labels, arrows, boxes, highlights or numbered callouts. Keep the figure sticky on the left while the page scrolls through the right column. Put the exact figure-linked Results paragraph and complete Chinese translation before all A/B/C cards. For each panel, provide only the panel conclusion, method used, and applicable method settings/parameters; do not add generic chart-reading lessons, bias essays, clinical extrapolation, logic-chain commentary, or reproduction instructions.

### Pass 5: Build and Verify Deliverables

- Write the report and ledger to a paper-specific output directory.
- Before drafting HTML, create the temporary JSON manifest required by `references/report-manifest.md` for every figure, panel, source-text unit, table, distinct clinical method, and method parameter item.
- Give every manifest item exactly one structured HTML element and complete every required field. Put figure-linked Results original/translation and panel cards in the right column, with the whole figure sticky on the left.
- Use temporary whole-figure files while drafting, but do not create panel crops or retain a final figure directory.
- After drafting, reopen the rendered paper and supplement and perform the independent source-first coverage pass required by `references/report-manifest.md`. Reconcile source counts/items against both manifest and report.
- Add the manifest-backed `workload-inventory` comment required by `references/output-contract.md` to the Markdown ledger.
- Run `scripts/validate_report.py` against the draft HTML, manifest, and ledger. Fix every failure; do not bypass validation.
- Run `scripts/finalize_report.py --manifest <manifest.json> --ledger <ledger.md>` only after validation succeeds; finalization must revalidate both deliverables before embedding images.
- Inspect the finished HTML at desktop and narrow widths. Confirm one complete image per figure, correct Results mapping and panel order, readable labels/tables, faithful bilingual text, and no overlap.
- Run the completion checklist from `references/output-contract.md`.

## Parallel Work

Use parallel subagents only when the user and runtime permit it. Keep the same model capability and reasoning depth as the main agent.

Recommended independent fact-extraction split:

- cohort, variables, Methods, parameters, thresholds;
- main/supplementary figures, tables, Results chain;
- Discussion, valuable citations, innovation, limitations.

Subagents do not decide the final verdict. The main agent must reopen the source, resolve conflicts, perform the evaluation, and generate the final files. Never mechanically concatenate subagent outputs.

## Evidence and Citation Discipline

- Do not invent missing methods, thresholds, versions, packages, citations, or results.
- Locate important claims by page, section, figure/table, or supplement identifier.
- When external lookup is available, verify bibliographic metadata and whether high-value Discussion citations support the claim for which they were cited.
- Keep unverified citations marked `Unverified` internally; tell the reader which databases or sources were checked, what remains unchecked, and how that limits the citation critique.
- Do not generate research topics or numeric paper scores.
- Do not merge main or supplementary panels, use grouped panel identifiers, or replace method cards with a compressed methods table.
- Do not crop or embed individual panel images. Separate panel explanation does not mean a separate image.
- Do not omit, paraphrase in place of, or silently shorten the required original Abstract, conclusion-bearing Results, Discussion, or Conclusion.
- Do not strengthen association into causation, discrimination into clinical utility, or statistical significance into clinical importance during translation.
- Do not use reusable teaching templates, meta-reporting phrases, or generic chart tutorials.
- Do not add generic reading tutorials, bias, clinical-meaning, logic-chain or reproduction fields to a panel card. Do include the method and its settings/parameters extracted from Methods and the corresponding legend.
- Do not estimate time, person-days, personnel, compute cost, difficulty, or feasibility in the workload ledger.

## Output Location

Default to a paper-specific folder under the active workspace's user-facing output directory. Use filenames exactly as specified in `references/output-contract.md`.
