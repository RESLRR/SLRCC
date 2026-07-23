# Clinical Whole-Figure and Results Protocol

## Visual Verification

Render and inspect the source. Extract each numbered figure as one readable image that preserves all panels, labels, axes, legends, units, annotations, risk tables and confidence bands. If a detail is unreadable, state what region was inspected, what remains unreadable, and which conclusion or parameter therefore cannot be confirmed; do not show an `Unclear` label or reconstruct it from the caption. Never create panel crops, duplicate images, CSS backgrounds or substitute media. Do not add overlay labels, arrows, boxes, highlights or numbered callouts to the source figure; use the author's existing panel labels and explain them in the right column.

## Sticky Figure Reader

Process figures in source order. Use one comparison row for each numbered figure:

- left: the complete figure image in a `figure-visual` container with `position:sticky`;
- right: one scrolling `figure-commentary` column containing mapped Results original text and translation first, followed by A/B/C panel cards;
- mobile and print: reset the image to `position:static` and stack image before commentary.

The page itself scrolls. Do not create a separate fixed-height or internally scrollable right-hand box. The sticky image remains visible while the reader moves through the longer commentary. Do not force equal column heights, clip text, shrink fonts or repeat the image.

Every labeled or visually distinct panel gets one card inside the parent figure's right column. For an unlabeled composite, use a position label such as `upper-left`, record the derivation internally, and do not invent an author label.

## Panel Cards: Only Three Questions

Every panel card is a plain text card and contains exactly:

- `panel-conclusion`: state the direct numerical/visual finding and the evidence-permitted conclusion, preserving direction, key estimate, uncertainty and negative or unstable result when reported.
- `method-used`: name the analysis or statistical method used for this panel and briefly state what it produced here.
- `settings-parameters`: list only the applicable settings or parameters, such as thresholds, adjustment set, sample/test details, software/version or figure-specific options supported by Methods, supplementary methods and the corresponding legend.

Do not add generic chart-reading tutorials, bias essays, clinical extrapolation, logic-chain commentary or reproduction instructions. Cross-check Methods, supplementary methods and the applicable legend. For missing, conflicting or inapplicable settings, use the three-part evidence explanation from `clinical-core.md`; never infer a default or replace the explanation with a status label.

Keep all three fields concise and panel-specific. Link method/parameter statements to the fuller method card and manifest parameter IDs. Do not reuse boilerplate across panels.

## Figure-Linked Source Text

Map every conclusion-bearing Results passage that describes or cites a figure. At the top of the right column, show the source location in plain language, then the exact original paragraph and its complete faithful Chinese translation before any panel card. Preserve estimates, intervals, P values, units, qualifiers and citation markers. Keep multiple passages in source order and show a shared passage once when it supports several panels. Do not use evidence-state tokens as visible headings. If no dedicated Results prose exists, state naturally that the article provides none; do not substitute the caption.

## Methods and Legends

Read the applicable figure legend for sample size, test, model, adjustment, summary statistic, error bars, significance marks, threshold, unit and special preprocessing. Put concise figure-specific facts in the relevant panel card and retain the complete audit in the Methods section. Cross-check every extracted legend setting against Methods as required by `methods-audit.md`.

## Tables and Supplement

Explain every main and supplementary table using the table-card contract. For supplementary figures, use the same sticky-image, right-column source translation and three-field panel rules. Inventory every supplementary figure and table, including negative findings and reproduction-critical details.

## Results Chain and Counting

Rebuild the chain as `cohort -> baseline -> primary analysis -> adjustment -> nonlinearity/dose-response -> subgroup -> sensitivity -> validation`, linking each step to its source text, figure or table.

- Count each numbered main figure once.
- Count each explicit panel once; count an unlabeled region only when it is a distinct analysis output.
- Count main tables, supplementary figures and supplementary tables separately.
- List each distinct analysis objective once and note repeated applications/locations.
- Do not estimate time, difficulty, personnel or compute resources.
