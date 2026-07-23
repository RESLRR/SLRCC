# Whole-Figure, Panel, Table, and Supplement Protocol

## Visual Verification

Render and visually inspect the source. Extract the actual whole-figure region rather than an entire PDF page. Preserve the complete numbered figure, panel labels, axes, legends, units, annotations, scale bars, and resolution needed to read it. If an element cannot be read reliably, mark it `Unclear`; do not reconstruct it from the caption.

Embed exactly one whole-figure image for each numbered main or supplementary figure. Do not create, retain, or embed individual panel crops, repeated thumbnails, or a second copy of the same figure. If the complete figure is dense, increase the extraction resolution and allow click-to-enlarge or full-width viewing without introducing a separate crop.

## Figure-Centered Reader

Process every main figure and supplementary figure in source order. Use one `figure-group` per numbered figure:

- left column: the one complete figure image;
- right column: corresponding Results original text and Chinese translation, the figure's role, sequential panel explanations, integrated conclusion, evidence boundary, and logic connection;
- narrow screen: stack the complete figure above the text while preserving source order.

Every labeled panel, such as Figure 3A, 3B, and 3C, must receive its own explanation inside the parent figure group. Do not split panels into separate images and do not merge their explanations into one generic paragraph.

If a composite figure lacks explicit labels, identify each visually distinct panel by position, such as `upper-left`, `upper-right`, or `bottom`, mark that identifier `Derived`, and explain it separately. Do not invent author labels.

For every figure:

1. identify its role in the paper's evidence chain;
2. inventory every visible panel before interpretation;
3. map every conclusion-bearing Results passage that directly describes or cites this figure;
4. transcribe that passage exactly, preserve its locator and citation markers, then provide a faithful Chinese translation;
5. explain every panel in display or label order;
6. state the integrated figure conclusion, what the evidence permits, and what it cannot establish.

If no dedicated Results passage exists, create the mapped Results text unit with an explicit `NR` explanation. Do not substitute the caption for Results prose without labeling the source as a caption.

## Every Panel

For each panel, first identify what it actually displays. Then explain:

- its specific question and purpose;
- its input data, groups, sample size when reported, and analysis unit;
- the reported method, software, version, function, parameter, and threshold relevant to this panel;
- how to read its actual axes, encodings, annotations, groups, uncertainty, and statistical markers;
- the direct visible or numerical result before interpretation, including negative or unstable findings;
- the model-supported or statistical inference, if different from direct observation;
- the author's stated conclusion and the conclusion actually supported;
- the paper-specific concepts, method settings, parameter effects, and common traps needed to understand this panel;
- panel-specific limitations, alternative explanations, and overclaiming risk;
- how the panel uses the previous step and supplies the next step.

Use the panel-card structure and manifest IDs in `report-manifest.md`. All panel cards remain separate structured elements, but they must be nested under the parent `figure-group` and must contain no `<img>` element. A caption paraphrase is not an explanation, and a generic method definition is not paper-specific teaching.

Do not predefine chart types or insert generic chart tutorials. Teaching must arise from the actual panel. When a method was explained earlier, refer back briefly but still explain this panel's distinct purpose, data, result, conclusion, setting, and limitation.

## Tables

Explain every main table and supplementary table. Cover its question, row/column structure, inputs, groups or models, important values, methods, thresholds, main result, negative or unstable findings, and relationship to the prose and figures. Include the corresponding Results source text and Chinese translation when the table carries a conclusion not already covered by a figure-linked Results unit.

Use the table-card structure and manifest IDs in `report-manifest.md`.

## Supplement

Inventory every supplementary figure and table. Use the same one-whole-figure rule and explain each labeled or visually distinct panel separately within its parent supplementary figure group. Identify supplement-only QC, parameters, sensitivity analyses, negative findings, validation, full candidate lists, and information required for reproduction.

## Objective Counting Rules

- Count a numbered main figure once regardless of its panels.
- Count each explicit panel label once.
- For an unlabeled composite, count each visually distinct panel and mark the count `Derived`.
- Do not count an inset or magnified region separately unless it functions as a distinct analysis output.
- Count main tables, supplementary figures, and supplementary tables separately.
- List a distinct analysis objective once; when the same analysis is applied repeatedly, report one analysis family and the number or locations of applications.

Do not estimate time, difficulty, personnel, or compute resources per panel or for the whole paper.
