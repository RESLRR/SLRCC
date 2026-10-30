---
name: paper-reader
description: Route deep reading of biomedical and bioinformatics papers to the correct specialist workflow, then enforce a shared source-first, manifest-driven report process. Use for bilingual paper reading, method teaching, figure interpretation, reproducibility audits, and evidence-boundary checks across clinical and computational studies.
---

# Paper Reader

Use this skill as the single entry point for the two specialist readers in this repository. It performs routing and run control; the specialist skill owns the domain-specific scientific rules and HTML field schema.

## Load the shared protocol

Read ../WORKFLOW_GUIDE.md before starting. Record workflow_kind=biomedical or workflow_kind=bioinformatics and schema_version=2 in the run manifest. Keep the run in a paper-specific directory with a source inventory, temporary manifest, draft HTML, Markdown ledger, and final self-contained HTML.

## Preflight

Do one short reconnaissance pass over the title, abstract, Methods and Results headings, figure legends, tables, supplement, code, data accessions, and corrections.

Record:

- supplied and missing sources;
- the dominant evidence chain in one sentence;
- the actual analysis unit;
- primary, auxiliary, and validation modules;
- the route decision and its uncertainty.

Use route status auto-confirmed when one route is clear and the sources are sufficient. Ask one focused confirmation only when the route is ambiguous, a required source is missing, or the route changes which conditional references must be loaded. Do not draft the full report while the route is blocked.

## Route

| Route | Choose when | Continue with |
| --- | --- | --- |
| Biomedical | Clinical cohorts, trials, diagnosis, prognosis, survival, causal inference, prediction, or clinical machine learning dominate the evidence chain | ../SKILL.md |
| Bioinformatics | GWAS/MR, bulk or single-cell omics, spatial/ATAC, proteomics, multi-omics, network pharmacology, docking, molecular dynamics, or computational perturbation dominate | ../bioinformatics-paper-reader/SKILL.md |

For mixed papers, route by the evidence chain that supports the primary conclusion and record the secondary methods. Do not force a method into a nearby category. SLRACRIVE is an analysis-result archive, not a reader route.

## Handoff

After choosing a route, load exactly the corresponding specialist skill and its conditional references. Do not copy the other specialist's output contract into the run.

Both specialists must:

1. inventory sources and figures/tables before drafting;
2. extract facts with source locators before evaluation;
3. reconcile paper, supplement, figures, tables, code, and data links;
4. build the temporary manifest before writing HTML;
5. perform an independent source-first coverage pass;
6. run the route-specific validator and finalizer;
7. visually inspect desktop, narrow, and print views.

Preserve original text, faithful Chinese translation, uncertainty, hedging, effect direction, units, thresholds, and citation markers. Do not invent missing methods, parameters, software versions, results, citations, or conclusions. Do not strengthen association into causation, prediction into validation, or computation into experiment.

## Deliverables

Return only the specialist workflow's required HTML report and Markdown ledger. Keep temporary manifests and extracted whole-figure assets out of the final output. If a legacy run lacks a ledger or route decision, stop at migration/preflight and do not silently bypass the quality gate.
