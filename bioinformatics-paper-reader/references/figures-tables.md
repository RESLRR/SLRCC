# Figure, Subfigure, Table, and Supplement Protocol

## Visual Verification

Render and visually inspect the source. Preserve figure labels, panel labels, axes, legends, units, annotations, scale bars, and readable resolution. If a visual cannot be read reliably, mark it `Unclear`; do not reconstruct it from the caption alone.

Crop the actual figure region rather than embedding an entire PDF page as the only view. Render at sufficient resolution to read axes, labels, legends, and annotations. If a complete composite figure becomes unreadable at report width, keep the complete figure for context and add a separate crop for each dense panel near that panel's explanation. Visually verify every crop against the source; never infer a crop-panel mapping from order alone.

## Every Figure and Every Subfigure

Process every main figure and every supplementary figure in source order. Every labeled subfigure or panel, such as Figure 3A, 3B, and 3C, must receive a separate explanation. Never merge several panels into one paragraph, even when they use the same method.

If a composite figure lacks explicit labels, identify each visually distinct subfigure by position, such as `左上`, `右上`, or `下方`, mark that local identifier `Derived`, and explain each separately. Do not invent missing author labels.

For every figure:

1. embed the complete figure near its explanation;
2. state the figure's role in the paper's evidence chain;
3. inventory all visible subfigures before interpreting them.

For every subfigure, first identify what it actually displays. Then explain:

- its specific question and purpose;
- its input data and analysis unit;
- the reported method, software, parameter, and threshold relevant to this subfigure;
- how to read its actual axes, visual encodings, annotations, groups, and statistical markers;
- the direct visible result;
- the model-supported or statistical inference, if different from direct observation;
- the author's stated conclusion;
- the conclusion the evidence permits;
- paper-specific limitations, alternative explanations, or overclaiming;
- how it connects to the previous and next subfigure or figure.

Use the panel-card structure and manifest IDs in `report-manifest.md`. All fields are mandatory. A caption paraphrase is not an explanation, and a generic method definition is not paper-specific teaching.

Do not predefine chart types or insert generic chart tutorials. Teaching must arise from the actual subfigure. When a method was explained earlier, refer back briefly but still explain this subfigure's distinct purpose, data, result, conclusion, and limitation.

## Tables

Explain every main table and supplementary table. Cover its question, row/column structure, inputs, groups or models, important values, methods, thresholds, main result, negative or unstable findings, and relationship to the prose and figures.

Use the table-card structure and manifest IDs in `report-manifest.md`.

## Supplement

Inventory and explain every supplementary figure and table. For every supplementary figure, explain each labeled or visually distinct subfigure separately using the same protocol. Identify supplement-only QC, parameters, sensitivity analyses, negative findings, validation, full candidate lists, and information required for reproduction.

## Objective Counting Rules

- Count a numbered main figure once regardless of its panels.
- Count each explicit panel label once.
- For an unlabeled composite, count each visually distinct subfigure and mark the count `Derived`.
- Do not count an inset or magnified region separately unless it functions as a distinct analysis output.
- Count main tables, supplementary figures, and supplementary tables separately.
- List a distinct analysis objective once; when the same analysis is applied repeatedly, report one analysis family and the number or locations of applications.

Do not estimate time, difficulty, personnel, or compute resources per panel or for the whole paper.
