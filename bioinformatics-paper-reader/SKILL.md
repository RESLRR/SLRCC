---
name: bioinformatics-paper-reader
description: Deeply read, translate, teach, and audit bioinformatics and omics research papers from PDFs, supplements, DOI links, article text, code repositories, or data accessions. Use for GWAS/SNP and Mendelian-randomization studies; bulk, single-cell, spatial, and ATAC sequencing; proteomics, metabolomics, multi-omics, machine learning, network pharmacology, molecular docking, virtual screening, molecular dynamics, and virtual knockout or perturbation studies. First identify the paper's actual analysis modules and ask the user to confirm them, then produce a Chinese teaching report with Abstract, Results, Discussion, and Conclusion source-text translations; whole-figure left/text-right readers with panel-by-panel explanations; exact method/parameter/software cards; reproducibility audit; and an objective figure/table workload inventory.
---

# Bioinformatics Paper Reader

Build an evidence-grounded, beginner-friendly deep reader for a bioinformatics paper. Keep this skill independent from `biomedical-paper-reader`; do not load or depend on the clinical skill's references or output rules.

## Shared workflow protocol

Read ../WORKFLOW_GUIDE.md conceptually as the common protocol for this run. Record workflow_kind=bioinformatics and schema_version=2 in the temporary run manifest. Use the same Inventory -> Extract -> Reconcile -> Audit -> Deliver gates, while keeping this reader's module-specific references and field schema.

## Stage 1: Inventory and Confirm Modules

1. Read `references/core.md` and `references/routing.md`.
2. Inventory the main paper, supplement, figure legends, tables, code, corrections, and data links.
3. Inspect enough Methods, Results, figures, and supplement headings to identify all material analysis modules. Treat the user's type label only as a prior.
4. Return the module-confirmation sheet required by `references/routing.md`.
5. If exactly one module set is strongly supported by the reconnaissance, mark the route auto-confirmed in the run manifest and continue. Ask the user for confirmation only when multiple module sets are plausible, a source is missing, or the later module choice would change the references loaded. When confirmation is needed, stop before full drafting; otherwise do not add an avoidable interaction.

## Stage 2: Load Confirmed References

After confirmation, always read:

- `references/core.md`
- `references/figures-tables.md`
- `references/report-manifest.md`
- `references/discussion-evidence.md`
- `references/output-contract.md`

Read only the confirmed conditional references:

- GWAS, SNP, MR, QTL, fine-mapping, or colocalization: `references/genetics.md`
- bulk RNA, scRNA, spatial, ATAC, scATAC, or multiome: `references/transcriptomics-epigenomics.md`
- proteomics, metabolomics, or multi-omics: `references/molecular-omics.md`
- machine learning or biomarker modeling: `references/modeling.md`
- network pharmacology, docking, virtual screening, or molecular dynamics: `references/structure-computation.md`
- virtual knockout or computational perturbation: `references/virtual-perturbation.md`

If a confirmed method is not covered, derive a paper-specific audit from `references/core.md`; do not force it into the nearest module.

## Execute the Full Reading

### Pass 1: Facts

- Extract reported facts before evaluation.
- Use `Reported`, `Derived`, `Inferred`, `NR`, `Unclear`, and `Unverified` exactly as defined in `references/core.md`.
- Locate important facts by page, section, figure, panel, table, supplement, code file, or data accession.
- Do not fill missing paper methods with customary practice.
- Transcribe the paper's Abstract, every Results passage that states or supports a conclusion, the complete Discussion, and the formal Conclusion when present. Preserve source order and attach page/section/paragraph locators before translating or evaluating them.

### Pass 2: Logic and Consistency

- Rebuild the chain from scientific question through data, preprocessing, analysis, filtering, validation, interpretation, and conclusion.
- Cross-check Abstract, Methods, Results, figures, tables, supplement, code, Discussion, and Conclusion.
- Track the actual analysis unit: participant, sample, library, cell, spot, variant, protein, metabolite, or simulation.

### Pass 3: Paper-Specific Teaching and Audit

- Generate teaching only after identifying what the paper actually did.
- Explain each method's role in this paper, the result it produced, the conclusion it supports, customary settings relevant to judging this use, and the concrete reported operation.
- Keep paper facts, customary methodology, and reproduction examples visibly separate.
- Evaluate thresholds, assumptions, multiplicity, leakage, pseudoreplication, validation, causal overclaiming, computational evidence inflation, reproducibility, real innovation, packaging-only innovation, unresolved issues, and method improvements.

### Pass 4: Figures and Tables

- Follow `references/figures-tables.md` without exception.
- Explain every main figure and every subfigure/panel separately in order, but organize all panel explanations under one whole-figure section.
- Never merge Figure 2A, 2B, and 2C into one generic paragraph.
- If a composite has no labels, identify each visually distinct subfigure by position and explain it separately while marking the local label `Derived`.
- Extract each actual whole-figure region at readable resolution. Do not use a full PDF page as the image when the figure occupies only part of that page.
- Embed exactly one complete image for each numbered figure. Do not create or embed separate panel crops, thumbnails, or repeated copies of the figure.
- Place the complete figure in the left column and its corresponding Results source passage, Chinese translation, sequential A/B/C explanations, integrated conclusion, teaching, and limitations in the right column. Stack the columns on narrow screens.

### Pass 5: Source Text and Translation

- Follow the text-unit contract in `references/report-manifest.md`.
- Show the complete Abstract as original text and faithful Chinese translation, followed by paper-specific teaching and a claims-to-evidence map.
- Map each conclusion-bearing Results passage to its main figure when applicable. Show the exact original passage, Chinese translation, conclusion, evidence source, and interpretation boundary inside that figure's right column. Keep unmapped Results passages in source order in a standalone bilingual Results subsection.
- Cover the complete Discussion in source order using paragraph-level or stable argument units. For each unit show original text, Chinese translation, the author's argument, its link to this paper's evidence, and useful cited literature or critique.
- Show the formal Conclusion as original text and translation. If no separate Conclusion exists, use the paper's explicit concluding passage and label the source; never invent one.
- Translate meaning rather than polishing away hedges, uncertainty, negation, modality, effect direction, or statistical qualifiers. Preserve gene symbols, software names, units, thresholds, and citation markers.

### Pass 6: Deliverables

- Create only the files required by `references/output-contract.md`.
- Before drafting HTML, create the temporary JSON manifest required by `references/report-manifest.md`; it is the report's completeness contract.
- Give every figure, panel, source-text unit, table, and distinct method a structured HTML element with the manifest ID and all required fields. Give every reported or missing-to-reproduce setting its own manifest-backed parameter item inside the method card. Nest panel cards and figure-linked Results text units inside their whole-figure group.
- Use temporary extracted whole-figure images when needed, but do not create panel crops or retain a final figure directory.
- After drafting, reopen the rendered paper and supplement and perform the independent source-first coverage pass required by `references/report-manifest.md`. Reconcile source counts and items against both manifest and report before running validation.
- Run `scripts/validate_report.py` against the draft HTML and manifest. Fix every failure; do not bypass or weaken validation.
- Run `scripts/finalize_report.py --manifest <manifest.json>` only after validation succeeds. Finalization must re-run the manifest validation before embedding images.
- Open and visually inspect the final HTML at desktop and narrow widths for legibility, correct panel order, exactly one complete image per figure, faithful source-text mapping, readable two-column layout, and non-overlapping text.

## Parallel Work

Use parallel subagents only when the user and runtime permit it. Keep the same model capability and reasoning depth as the main agent. Good independent fact-extraction splits include methods/parameters, figures/panels/tables, and Discussion/citations. The main agent must reopen the source, resolve conflicts, perform the final evaluation, and build the files. Never concatenate subagent drafts mechanically.

## Hard Constraints

- Do not skip, merge, or collectively summarize labeled main-figure panels; separate explanation does not mean a separate image or crop.
- Do not merge supplementary panels or use grouped identifiers such as `8A-B`, `8A/8B`, or `8A and 8B`.
- Do not crop, embed, or repeat individual panel images. Use one complete image per numbered main or supplementary figure.
- Do not omit, paraphrase in place of, or silently shorten the required original Abstract, conclusion-bearing Results passages, Discussion, or Conclusion. Mark unreadable or unavailable text explicitly.
- Do not mistranslate association as causation or strengthen hedged author language.
- Do not treat a compressed methods summary table as a substitute for complete method cards and parameter teaching.
- Do not preselect teaching topics or chart types before reading the actual paper.
- Do not call computational prediction experimental validation.
- Do not invent methods, parameters, versions, functions, results, or citations.
- Do not generate research topics or numeric paper scores.
- Do not estimate time, personnel, compute cost, difficulty, or three-month feasibility in the workload ledger.
- Count workload only as main figures, main-figure panels, main tables, supplementary figures, supplementary tables, and the paper's distinct analysis items.
