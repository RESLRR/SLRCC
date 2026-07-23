# Clinical Core

## Contents

- Evidence states
- Research classification
- Scientific question
- Study logic
- Cohort and time axis
- Variables and data handling
- Consistency checks

## Evidence States

- `Reported`: explicitly stated by the authors.
- `Derived`: directly calculable from reported data.
- `Inferred`: a reasoned interpretation not explicitly reported.
- `NR`: not reported.
- `Unclear`: internally inconsistent, ambiguous, or unreadable.
Keep these states in the temporary manifest and audit logic. In reader-facing prose, replace tokens such as `Reported:`, `NR:`, or `Unclear:` with natural Chinese sentences that state the source and limitation directly.

- `Unverified`: external citation or metadata not independently checked.

Keep factual extraction, teaching explanation, and methodological evaluation visibly separate in the final report.

## Research Classification

Identify:

- design: cross-sectional, case-control, retrospective/prospective cohort, diagnostic, RCT, systematic review/meta-analysis, or other;
- aim: description, association, prognosis, prediction, diagnosis, causal effect, or treatment effect;
- source: MIMIC/eICU, registry, claims, public database, single center, or multicenter cohort;
- method tags: survival, competing risk, propensity methods, target-trial emulation, machine learning, longitudinal/repeated measures, trajectory, clustering, internal/external validation.

Use one main type plus all applicable tags.

## Scientific Question

Reconstruct:

1. clinical background;
2. established knowledge;
3. unknown or disputed point;
4. gap claimed by the authors;
5. primary and secondary hypotheses;
6. PICO, PECO, or PICOTS;
7. the question the data can answer;
8. the question the authors actually answered;
9. any broader question introduced only in Discussion.

For prediction, specify target, prediction time, feature window, and horizon. For causal inference, specify exposure/intervention, comparator, target population, time zero, outcome, and estimand.

## Study Logic

Rebuild the paper as:

`clinical problem -> gap -> hypothesis -> data -> cohort -> variables -> cleaning -> primary analysis -> subgroup/sensitivity analysis -> validation -> figures/tables -> conclusion`

For every step record purpose, input, method, output, linked figure/table, and whether it is central or decorative.

## Cohort and Time Axis

Extract database/version, data years, sites, unit of analysis, inclusion/exclusion criteria, attrition counts, final sample, event count, repeated admissions, patient deduplication, and development/validation/test cohorts.

Create a time-axis table covering enrollment, time zero, exposure window, feature window, landmark, follow-up start, outcome window, and maximum follow-up. Audit reverse causality, immortal-time or guarantee-time bias, overlapping exposure/outcome windows, and future-information leakage.

For MIMIC/eICU, also extract subject/hospital/ICU-stay identifiers, tables, ITEMIDs, ICD codes, first-stay logic, joins, and SQL/cohort logic when reported. Record missing implementation details as `NR` internally, but write ????????? in the reader-facing report.

## Variables and Data Handling

Build a variable dictionary for exposures/predictors, outcomes, covariates, confounders, mediators, and effect modifiers. Record clinical definition, code/field, unit, measurement window, aggregation rule, outlier handling, missingness, missingness strategy, and imputation.

Identify variables actually adjusted for, plausible omitted confounders, variables that may be mediators/colliders, and definitions insufficient for reproduction.

## Consistency Checks

Check:

- Abstract vs Results: sample, effects, performance, conclusion.
- Introduction vs Methods: question-method alignment.
- Methods vs Results: unannounced or missing analyses.
- Text vs figures/tables: sample, direction, numeric values.
- Main paper vs supplement: cohort, parameters, results.
- Results vs Discussion: overinterpretation.
- Conclusion vs evidence: association/prediction/causal boundary.

