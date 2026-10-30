# Shared Paper-Reading Workflow Protocol

This file is the common operating contract for the two readers in this repository. The domain skills keep their own scientific rules, but they share the same run discipline.

## Version and run identity

Use schema version 2 for new runs. Create a paper-specific run directory with:

- source inventory: paper, supplement, protocol, code, data links, corrections, and access dates;
- run manifest: paper identifier (DOI, PMID, accession, or stable title), workflow kind, schema version, module decision, and source checksums when available;
- temporary assets: extracted complete figures only;
- draft HTML and Markdown ledger;
- final self-contained HTML and ledger.

Keep the run manifest beside the draft, and remove temporary images and the temporary JSON manifest only after validation and finalization pass. Never overwrite another paper's run directory.

## Preflight gate

Before detailed reading, do one short reconnaissance pass:

1. Inventory every supplied source and record what is missing.
2. Classify the paper's dominant design and the actual analysis modules.
3. Write the evidence chain from question to conclusion in one sentence.
4. Decide which conditional reference files are needed.
5. Record one of "confirmed", "auto-confirmed", or "blocked" in the run manifest.

Proceed without asking a confirmation question when the route is unambiguous, the source set is sufficient, and no conditional module is disputed. Ask one focused confirmation only when the route is ambiguous, a source is missing, or a later read would materially change the reference set. Never start full report drafting while the run is "blocked".

## Shared execution order

Use the same five gates in both workflows:

1. **Inventory** — source list, figures/tables, analysis units, and missing materials.
2. **Extract** — reported facts and source locators, without evaluation.
3. **Reconcile** — cross-check samples, methods, parameters, figures, supplement, and code.
4. **Audit** — paper-specific teaching, limitations, reproducibility, and evidence boundaries.
5. **Deliver** — manifest-first HTML/ledger, validation, finalization, and visual inspection.

Keep facts, customary context, and evaluation in separate fields. Do not fill an absent paper detail with a customary setting.

## Evidence presentation

Both workflows keep machine-readable evidence states in the manifest and validator. The visible policy is domain-specific:

- the clinical reader explains the evidence in three visible parts (author statement, source check, meaning/impact) and hides state-code badges;
- the bioinformatics reader may show the state in the compact method/parameter fields and ledger because its validator and output contract use those fields, but it must still explain the source and consequence.

Neither workflow may invent methods, parameters, software versions, results, citations, or conclusions. Both must preserve hedging, uncertainty, effect direction, units, thresholds, and citation markers.

## Source-first completeness

Build the temporary manifest from the rendered source before drafting. After drafting, perform a second source-first pass without using the manifest as the checklist. Reconcile both passes against the report and ledger. The validator checks internal one-to-one coverage; the second pass catches items omitted from both the manifest and report.

## Quality gate

Do not run finalization until the draft validator passes. Then run finalization, which re-validates before embedding images. Inspect desktop, narrow, and print views. Confirm one complete image per numbered figure, no panel crops, correct figure-linked Results order, faithful bilingual text, readable tables, and no external assets.

The canonical commands are:

    python scripts/validate_report.py <manifest.json> <draft.html> --ledger <ledger.md>
    python scripts/finalize_report.py <draft.html> <final.html> --manifest <manifest.json> --ledger <ledger.md>

For the bioinformatics reader, use the equivalent commands from its scripts directory. If a legacy report has no ledger, treat it as a migration task rather than silently bypassing the gate.

## Domain boundary

The root skill is the clinical/biomedical reader. The bioinformatics skill is the omics/computational reader. A paper that crosses the boundary is routed by the dominant evidence chain; explain the mismatch and load only the references needed for the confirmed route. The SLRACRIVE repository is a result archive and is not a reader entrypoint.
