# Figures, Tables, and Results Teaching

## Contents

- Visual extraction
- Figure-panel protocol
- Table protocol
- Supplement protocol
- Results chain

## Visual Extraction

Render the PDF and visually verify every extracted figure. Preserve panel labels, axes, legends, units, annotations, and readable resolution. If a visual cannot be read reliably, mark it `Unclear`; do not reconstruct it from the caption alone.

## Figure-Panel Protocol

Embed each main figure near its explanation. Treat panels A, B, C, and so on separately. For each panel explain:

1. the question and role in the paper's evidence chain;
2. relationship to preceding/following figures;
3. axes, units, colors, points, lines, bands, errors, references, and symbols;
4. cohort, sample/event count, variables, and measurement window;
5. preprocessing, method, software, parameters, and thresholds;
6. why the method is used and how a beginner should understand it;
7. direct visual observation versus model-supported inference;
8. author claim versus what the evidence permits;
9. effect size, interval, P value, discrimination/calibration, and clinical meaning;
10. visual distortion, selective display, multiplicity, optimized cutoffs, leakage, overfitting, or overclaiming;
11. data, steps, and settings required to reproduce it;
12. reproduction difficulty (low/medium/high) and the main obstacle.

Do not estimate time for an individual panel. Estimate workload only for the whole paper.

Teach forest plots, Kaplan-Meier curves, splines, ROC curves, calibration, decision curves, and SHAP using the paper's actual visual and numbers.

## Table Protocol

For every main table explain its question, row/column structure, groups/models, data, method, important numbers, crude versus adjusted estimates, OR/RR/HR/beta/CI/P-value interpretation, Table 1 confounding implications, subgroup versus interaction P values, clinical relevance, support for the prose, hidden negative/unstable findings, and reproduction requirements.

## Supplement Protocol

Inventory and explain every supplementary figure/table. Classify each as cohort/variable detail, quality control, model parameter, subgroup, sensitivity analysis, negative result, external validation, or method detail.

Look for missing parameters, inconsistent samples, failed models, negative analyses, weakened conclusions, and information essential for reproduction.

## Results Chain

Rebuild results as:

`cohort -> baseline -> primary analysis -> adjustment -> nonlinearity/dose-response -> subgroup -> sensitivity -> validation`

Link every step to figures/tables, report key values, distinguish statistical from clinical meaning, and state whether the step strengthens the claim or merely increases analysis volume.

