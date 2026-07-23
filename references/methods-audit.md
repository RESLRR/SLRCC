# Methods, Parameters, and Bias Audit

## Contents

- Method ledger
- Threshold audit
- Embedded teaching
- General statistical checks
- Study-specific modules
- Reporting guidelines

## Method Ledger

Extract analyses in actual execution order:

| Step | Purpose | Input | Method/model | Adjustment | Software/package | Version/function | Parameter/threshold | Threshold source | Output |
|---|---|---|---|---|---|---|---|---|---|

Never infer unreported versions, functions, seeds, tuning ranges, or defaults.

Before writing HTML, inventory each distinct operation that constructs the cohort, defines exposure/outcome/predictors, handles missingness, transforms data, selects features, estimates effects, predicts outcomes, validates models, or tests robustness. Give each operation a method manifest ID and a complete method card using `report-manifest.md`. A compressed summary table does not replace the cards.

Within every method, create a separate manifest-backed parameter item for each eligibility rule, exclusion cutoff, time window, variable definition, database field/code/ITEMID, aggregation or deduplication rule, missingness decision, software version, function option, model term, adjustment variable, tuning choice, decision threshold, seed, validation setting and sensitivity-analysis setting. Use `NR` internally only for a required setting that an applicable source should report but omits; use `NotApplicable` when a source is not expected to contain the item. Do not combine unrelated settings into one item or let the parameter list be empty.

## Methods-Legend Cross-Extraction

Extract every method and parameter in two independent passes:

1. read Methods and supplementary methods for the planned procedure and global settings;
2. read every applicable main or supplementary figure legend for the settings attached to that output.

For every parameter item, record `methods_state`, `methods_source`, `legend_state`, and `legend_source` separately. Keep evidence states in manifest metadata only. In the report, every parameter item must contain `author-statement`, `source-check`, and `meaning-impact` as defined in `clinical-core.md`. The source check must identify what was found in Methods, supplementary methods, and each applicable legend; explicitly distinguish a silent applicable source from an inapplicable source.

Add `methods-legend-crosscheck` to every method card. State what agrees, what appears only in Methods, what appears only in the legend, and any conflict in sample size, model, adjustment set, statistical test, threshold, units, error bars or multiplicity correction. Preserve both values when sources conflict. Explain the concrete consequence for interpretation and reproduction; never silently choose one or replace the explanation with a status label.

## Threshold Audit

Classify each threshold internally as guideline/prior literature, prespecified protocol, data-driven, ROC/Youden, quantile, software default, author judgment, not reported, or not applicable.

Explain why it was used, whether it was selected on the full dataset or training data, how alternative thresholds could change the result, whether continuous information was lost, and whether sensitivity analysis was performed.

For each parameter item, state the actual paper value or missing item; exact Methods, supplementary-methods and legend evidence; meaning; effect of changing it; customary methodological context; leakage/optimism implications; and the reproduction decision. Express these through the three-part evidence explanation, keeping paper facts, customary practice and suggested reproduction choices separate.

## Embedded Teaching

Teach a concept where it first appears in Methods, Results, a figure, a table, the supplement, or Discussion. Explain in plain language:

- what problem it solves;
- input and output;
- key assumptions;
- how this paper used it;
- how to read the paper's actual number;
- common misinterpretations;
- whether its use here is defensible.

Later occurrences should link back or briefly remind, not repeat a long lesson.

Keep paper facts, customary methodology, and reproduction examples visibly separate. Teaching must be generated from the method actually used in this paper. Do not insert a predefined lesson merely because a familiar method name appears.

## General Checks

Audit descriptive summaries, group comparisons, normality assumptions, univariable screening, multivariable adjustment, events per parameter, collinearity, continuous-variable categorization, nonlinearity, interaction, multiplicity, missing data, model diagnostics, sensitivity analyses, and clinical versus statistical importance.

## Conditional Modules

### Survival

Check time origin, censoring, proportional hazards, time-dependent exposure/covariates, competing risks, effect interpretation, and absolute risk.

### Machine Learning and Prediction

Check target and prediction time, feature availability, patient-level splitting, feature selection timing, preprocessing leakage, cross-validation nesting, class imbalance, hyperparameter tuning, comparator models, discrimination, calibration, decision curves, external validation, and causal overstatement. Use TRIPOD/TRIPOD+AI and PROBAST/PROBAST+AI as applicable.

### Causal Inference

Check causal contrast/estimand, time zero, DAG or covariate rationale, propensity estimation, matching/weighting, overlap/positivity, balance diagnostics, treatment switching, informative censoring, negative controls, sensitivity to unmeasured confounding, and target-trial principles.

### Diagnostic Studies

Check index test, reference standard, threshold origin, blinding, spectrum bias, verification bias, sensitivity/specificity, likelihood ratios, calibration, and STARD/QUADAS-2 items.

### Longitudinal and Trajectory Studies

Check visit timing, repeated-measure structure, GEE/mixed-model assumptions, missing follow-up, trajectory class selection, class stability, posterior probabilities, and external reproducibility.

### RCTs

Check sequence generation, allocation concealment, blinding, adherence, protocol deviations, intention-to-treat, attrition, outcome switching, multiplicity, CONSORT reporting, and absolute effects.

### Systematic Reviews and Meta-analyses

Check protocol/registration, search coverage, screening, duplicate extraction, risk-of-bias tool, effect metric, heterogeneity, model choice, subgroup/meta-regression credibility, publication bias, certainty assessment, and PRISMA reporting.

## Reporting Guidance

Apply only relevant guidance: STROBE, RECORD, TRIPOD/TRIPOD+AI, PROBAST/PROBAST+AI, STARD, QUADAS-2, CONSORT, ROBINS-I, or PRISMA. Use these as audit aids, not automatic verdict generators.
