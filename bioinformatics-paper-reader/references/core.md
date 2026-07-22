# Core Reading and Teaching Rules

## Evidence States

Use these labels consistently:

- `Reported`: explicitly stated in the paper, supplement, code, or repository.
- `Derived`: directly calculated or organized from reported material.
- `Inferred`: plausible interpretation not explicitly stated by the authors.
- `NR`: information needed for interpretation or reproduction was not reported.
- `Unclear`: ambiguous, internally inconsistent, or unreadable.
- `Unverified`: external source or citation has not been independently checked.

Never substitute customary settings for missing paper facts.

## Facts Before Evaluation

Work in this order:

1. inventory all available materials;
2. extract paper facts and evidence locations;
3. reconcile samples, analysis units, methods, parameters, and outputs;
4. identify contradictions and missing information;
5. evaluate methods, evidence strength, innovation, and conclusions.

## Paper-Specific Teaching

Generate teaching from the paper rather than from a predefined syllabus. For an actual method or result, explain only what is needed to understand this paper:

- why the authors used it at this point in the study;
- its actual input, analysis unit, transformation, and output;
- the concrete result obtained here;
- the conclusion the result supports and the conclusion it cannot support;
- customary settings relevant to judging the reported use;
- the reported software, package, function, version, parameter, threshold, and operation;
- how changing an important setting could affect this result.

Keep three layers visibly separate:

- paper fact;
- customary methodological context;
- optional reproduction example or pseudocode.

Do not teach a chart, method, model, or assumption until it actually appears and matters in the paper. Explain a repeated method fully at its first substantive use; later panels may refer back, but each panel still requires its own purpose, result, conclusion, and limitation.

## Scientific and Analysis Logic

Reconstruct:

`scientific question -> data source -> sample selection -> preprocessing/QC -> primary analysis -> filtering -> downstream analysis -> validation -> biological interpretation -> conclusion`

For every major step state its purpose, input, analysis unit, method, output, filtering rule, link to the next step, and downstream consequences if the step is biased.

## Data and Analysis Units

Track separately participants, biospecimens, libraries, cells, spots, variants, genes, peaks, proteins, metabolites, compounds, structures, trajectories, and repeated measurements. Report the number entering each major analysis. Do not treat cells, spots, features, or simulation frames as independent biological replicates.

## Universal Method Audit

Extract when actually relevant:

- raw versus processed input;
- QC and exclusion thresholds;
- reference genome, annotation, and database versions;
- alignment, quantification, peak calling, identification, or feature extraction;
- normalization, transformation, missingness, outliers, and batch correction;
- design matrix, pairing, repeated measures, covariates, and confounders;
- statistical model, assumptions, effect size, interval, P value, multiplicity correction, and threshold;
- internal, external, experimental, or computational validation;
- software, package, function, version, random seed, and code availability.

For each important parameter record its value, purpose, source location, evidence state, customary context, sensitivity to change, and reproduction consequence if missing.

## Evidence Boundaries

Distinguish descriptive observation, statistical association, prediction, genetic causal inference, spatial co-occurrence, regulatory inference, computational perturbation, molecular binding prediction, experimental validation, and clinical validation. Multiple computations built from the same assumptions are not automatically independent evidence.
