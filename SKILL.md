---
name: biomedical-paper-reader
description: Deeply read and audit biomedical research papers, especially clinical studies, MIMIC/eICU database analyses, observational cohorts, survival analyses, causal inference studies, diagnostic studies, prediction models, and clinical machine-learning papers. Use when the user provides a paper PDF, supplement, DOI, or article text and wants figure-by-figure teaching, methods/threshold/software extraction, Discussion and key-reference analysis, reproducibility assessment, or a self-contained HTML reading report plus a Markdown methods and workload ledger. The current implementation routes clinical research; flag bioinformatics or wet-lab dominant papers for a future module instead of forcing the clinical workflow.
---

# Biomedical Paper Reader

Produce an evidence-grounded, beginner-friendly deep reader for a clinical paper. Extract facts before judging them, teach methods where they first appear, and generate two final files: one self-contained HTML report and one Markdown methods/workload ledger.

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
- `references/discussion-evidence.md`: Discussion argument map, key citations, innovation, unresolved issues, and improvements.
- `references/output-contract.md`: exact HTML and Markdown deliverables.

## Execute in Four Passes

### Pass 1: Inventory and Facts

- Inventory the main paper, supplementary methods, supplementary figures/tables, protocol, code, and corrections.
- Render or inspect PDF pages visually; do not rely on extracted text for figures or complex tables.
- Extract reported facts without evaluating study quality.
- Use the evidence states `Reported`, `Derived`, `Inferred`, `NR`, `Unclear`, and `Unverified` exactly as defined in `references/clinical-core.md`.

### Pass 2: Consistency Check

Cross-check Abstract vs Results, Introduction vs Methods, Methods vs Results, prose vs figures/tables, main paper vs supplement, Results vs Discussion, and Conclusion vs the actual evidence.

### Pass 3: Methodological Evaluation

Only after facts are fixed, evaluate bias, confounding, temporality, leakage, overfitting, model assumptions, threshold choices, validation, overclaiming, real innovation, packaging-only innovation, unresolved questions, and method improvements.

### Pass 4: Build and Verify Deliverables

- Write the report and ledger to a paper-specific output directory.
- Use temporary local image files while drafting if needed, but do not retain a final figure directory.
- Run `scripts/finalize_report.py` to embed local report images as data URIs and verify that the final HTML has no external asset dependency.
- Inspect the finished HTML visually and confirm that figures, labels, tables, navigation, and text do not overlap or become unreadable.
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
- Mark unverified citations `Unverified` rather than assuming they are valid.
- Do not generate research topics or numeric paper scores.

## Output Location

Default to a paper-specific folder under the active workspace's user-facing output directory. Use filenames exactly as specified in `references/output-contract.md`.

