# SLRCC

SLRCC contains one routing skill and two specialist, manifest-driven paper-reading workflows:

| Skill | Entry point | Best for | Validation |
| --- | --- | --- | --- |
| Paper Reader Router | paper-reader/SKILL.md | Automatic preflight and routing between the two readers | Both validator suites |
| Biomedical Paper Reader | SKILL.md | Clinical, cohort, survival, causal, diagnostic, prediction, and clinical ML papers | python scripts/test_validate_report.py |
| Bioinformatics Paper Reader | bioinformatics-paper-reader/SKILL.md | GWAS/MR, bulk and single-cell omics, spatial/ATAC, proteomics, network pharmacology, docking, and computational perturbation | python bioinformatics-paper-reader/scripts/test_validate_report.py |

The recommended entry point is $paper-reader. Both specialist workflows follow WORKFLOW_GUIDE.md: preflight routing, facts before evaluation, manifest-first drafting, a source-first second pass, and validation before finalization.

The root SKILL.md, references/, and scripts/ are the canonical clinical workflow. The biomedical-paper-reader path is a legacy placeholder kept for compatibility; use the root entry point above.

## Local checks

Run both validator self-tests from the repository root:

    python scripts/test_validate_report.py
    python bioinformatics-paper-reader/scripts/test_validate_report.py

The two workflows deliberately keep different domain schemas. Do not copy a report, manifest, or validator fixture between them without adapting its workflow-specific contract.
