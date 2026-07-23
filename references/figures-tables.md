# Clinical Whole-Figure, Panel, Table, and Results Protocol

## Visual Verification

Render and visually inspect the source. Extract the actual whole-figure region rather than a full PDF page. Preserve the complete numbered figure, panel labels, axes, legends, units, annotations, risk tables, confidence bands and resolution needed to read it. Mark unreadable elements `Unclear`; do not reconstruct them from the caption.

Embed exactly one whole-figure image for each numbered main or supplementary figure. Do not create, retain, or embed panel crops, repeated thumbnails, CSS backgrounds, SVG/object/canvas substitutes, or a second copy. If the figure is dense, increase extraction resolution and allow offline click-to-enlarge or full-width viewing.

## Figure-Centered Reader

Process figures in source order. Use one `figure-group` per numbered figure:

- left column: the one complete figure image;
- right column: corresponding Results original text and Chinese translation, figure role, sequential A/B/C panel explanations, integrated conclusion, clinical meaning, evidence boundary and logic connection;
- narrow screen: stack the complete figure above the text.

Every labeled or visually distinct panel receives its own explanation inside the parent figure group. Do not split panels into separate images and do not merge their explanations into one generic paragraph. For unlabeled composites, use position labels such as `upper-left`, mark them `Derived`, and do not invent author labels.

For every figure:

1. identify its role in the clinical evidence chain;
2. inventory every visible panel;
3. map every conclusion-bearing Results passage that describes or cites it;
4. transcribe the exact passage with locator and citation markers, then translate it faithfully;
5. explain each panel in display/label order;
6. state the integrated conclusion, clinical meaning, evidence boundary and connection to the next analysis.

If no dedicated Results passage exists, create an explicit `NR` mapped unit. Do not silently substitute the caption for Results prose.

## Every Panel

For each panel explain:

- the clinical question and why it appears here;
- cohort, sample/events, analysis unit, time zero, feature/exposure window and outcome/follow-up window;
- variables, groups, reference categories and adjustments;
- reported method, software, version, function, parameters and thresholds;
- how to read the actual axes, units, colors, points, lines, bands, errors, reference lines, risk sets and statistical markers;
- direct visible/numerical result before interpretation, including negative or unstable findings;
- effect size, uncertainty, statistical meaning and clinical meaning;
- author claim versus evidence-permitted conclusion;
- the method/statistical/clinical concepts needed to understand this actual panel, including common traps;
- selection, confounding, measurement, immortal-time, competing-risk, leakage, multiplicity, overfitting, cutoff optimization, calibration or other paper-specific risks;
- connection to adjacent analyses and concrete reproduction needs.

Use the panel-card schema in `report-manifest.md`. Panel cards are separate structured elements but contain no image. Teaching must arise from the actual panel, not a predefined chart list. When a method repeats, focus the later explanation on changed cohorts, windows, variables, estimates, thresholds or inference boundaries.

## Tables

Explain every main and supplementary table. Cover its question, rows/columns, groups/models, cohort/time axis, sample/events, missingness, crude versus adjusted estimates, OR/RR/HR/beta/CI/P-value interpretation, Table 1 confounding implications, subgroup versus interaction P values, negative/unstable findings, clinical meaning and reproduction requirements.

Include corresponding Results original text and translation when a table carries a conclusion not already covered by a figure-linked Results unit. Use the table-card schema in `report-manifest.md`.

## Supplement

Inventory every supplementary figure and table. Use the same one-whole-figure rule and explain every panel inside its parent group. Identify cohort/variable details, QC, model parameters, subgroups, sensitivity analyses, negative findings, external validation and reproduction-critical information.

## Results Chain

Rebuild results as:

`cohort -> baseline -> primary analysis -> adjustment -> nonlinearity/dose-response -> subgroup -> sensitivity -> validation`

Link every step to its Results source text, figure or table. Distinguish statistical significance, effect magnitude, uncertainty, discrimination, calibration, decision usefulness and clinical applicability.

## Objective Counting Rules

- Count each numbered main figure once regardless of panels.
- Count each explicit panel label once.
- For unlabeled composites, count visually distinct panels and mark them `Derived`.
- Do not count an inset separately unless it is a distinct analysis output.
- Count main tables, supplementary figures and supplementary tables separately.
- List a distinct analysis objective once and note repeated applications/locations.

Do not estimate time, difficulty, personnel or compute resources.
