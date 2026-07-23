# Clinical Whole-Figure and Results Protocol

## Visual Verification

Render and inspect the source. Extract each numbered figure as one readable image that preserves all panels, labels, axes, legends, units, annotations, risk tables and confidence bands. Mark unreadable details `Unclear`; do not reconstruct them from the caption. Never create panel crops, duplicate images, CSS backgrounds or substitute media.

## Balanced Figure Group

Process figures in source order. Build each `figure-group` in two tiers:

1. comparison row: complete figure on the left, compact panel cards on the right;
2. source-text row: mapped Results original text and Chinese translation in a full-width bilingual block below.

Keep the figure slightly wider than the commentary column. Do not force equal heights, clip text, add internal scrolling, shrink the font or repeat the image to manufacture visual balance. Stack image, panel cards and source text naturally on narrow screens.

Every labeled or visually distinct panel gets one card inside the parent figure's right column. For an unlabeled composite, use a position label such as `upper-left`, mark it `Derived`, and do not invent an author label.

## Panel Cards: Only Two Questions

Every panel card contains exactly two content fields:

- `how-to-read`: teach how to read this actual result graphic—identify axes or rows/columns, groups/colors/symbols, reference line, uncertainty display and the order in which to compare them. Explain only the concepts needed to read what is shown; do not insert a generic chart tutorial.
- `panel-conclusion`: state the direct numerical/visual finding and the evidence-permitted conclusion, preserving direction, key estimate, uncertainty and negative or unstable result when reported.

Do not put cohort construction, time axis, method names, software, parameters, thresholds, bias analysis, clinical implications, logic-chain commentary or reproduction instructions in panel cards. Extract those once in the dedicated cohort, Methods, table and audit sections. A panel may refer the reader to a method ID, but must not repeat the method lesson.

Keep both fields concise and panel-specific. Do not reuse boilerplate across panels.

## Results Source Text

Map every conclusion-bearing Results passage that describes or cites a figure. Place the exact original and faithful Chinese translation below the comparison row, not beside the image. Keep the source locator. If no dedicated Results prose exists, create an explicit `NR` mapped text unit rather than substituting the caption.

## Methods and Legends

Read the applicable figure legend for sample size, test, model, adjustment, summary statistic, error bars, significance marks, threshold, unit and special preprocessing. Send these facts to the method/parameter audit; do not expand the panel card. Cross-check every extracted legend setting against Methods as required by `methods-audit.md`.

## Tables and Supplement

Explain every main and supplementary table using the table-card contract. For supplementary figures, use the same one-image, compact-panel and full-width source-text rules. Inventory every supplementary figure and table, including negative findings and reproduction-critical details.

## Results Chain and Counting

Rebuild the chain as `cohort -> baseline -> primary analysis -> adjustment -> nonlinearity/dose-response -> subgroup -> sensitivity -> validation`, linking each step to its source text, figure or table.

- Count each numbered main figure once.
- Count each explicit panel once; count an unlabeled region only when it is a distinct analysis output and mark it `Derived`.
- Count main tables, supplementary figures and supplementary tables separately.
- List each distinct analysis objective once and note repeated applications/locations.
- Do not estimate time, difficulty, personnel or compute resources.
