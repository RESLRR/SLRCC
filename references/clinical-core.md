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
- `NotApplicable`: the source or check does not logically apply to this item; this is not missing reporting.

- `Unverified`: external citation or metadata not independently checked.

Keep all state codes in the temporary manifest and validation logic only. Do not expose English codes, Chinese status translations, colored status pills, or an `Evidence state` column in the reader-facing HTML or Markdown.

## Reader-Facing Evidence Explanation

For every method setting, threshold, parameter, missing detail, ambiguous value, derived value, inference, or unverified citation, write three short, concrete parts:

1. `author-statement`: **What the authors did or wrote**. Give the actual value, rule, model, wording, calculation, ambiguity, or absent item. Do not merely say that it was reported or not reported.
2. `source-check`: **Where the evidence is**. Name every relevant location checked and state what each contained: Methods subsection, supplementary methods, figure/table legend, protocol, code, or external database. Distinguish a silent applicable source from a source to which the item does not apply.
3. `meaning-impact`: **What this means**. Explain the consequence for understanding the result and for reproduction or credibility. Missing information is a reporting limitation, not automatic proof that the analysis is wrong.

Use evidence-specific wording:

- Explicit fact: state the value and location, then explain its role and whether it is sufficient to reproduce.
- Derived value: show the inputs and formula, then explain why it was calculated rather than quoted.
- Inference: state the observed clues, the interpretation, and a plausible alternative; do not present it as author wording.
- Not reported: name the expected sources checked, explain exactly what cannot be reconstructed or judged, and state whether the omission is minor, material, or potentially bias-relevant.
- Not applicable: explain why that source would not normally contain the item; do not describe this as missing reporting.
- Unclear/conflicting: present both readings or values and their locations, then explain which conclusion or reproduction step remains uncertain.
- Unverified citation: state what was searched, what could not be checked, and which interpretation therefore remains provisional.

Bad: `NR: random seed not reported.`

Good: `The authors did not state the random seed. The Statistical analysis section, supplementary methods, and Figure 3 legend were checked and none contained this setting. The random split therefore cannot be reproduced exactly, but this omission alone does not prove that the model result is invalid.`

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

For MIMIC/eICU, also extract subject/hospital/ICU-stay identifiers, tables, ITEMIDs, ICD codes, first-stay logic, joins, and SQL/cohort logic when reported. Record missing implementation details as `NR` internally. In the report, use the three-part evidence explanation to state the expected locations checked, the missing implementation detail, and the exact cohort or SQL step that cannot be reproduced.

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

