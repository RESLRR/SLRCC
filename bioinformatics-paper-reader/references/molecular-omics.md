# Proteomics, Metabolomics, and Multi-Omics Audit

Apply only to confirmed modules and explain only the methods used in the paper.

## Proteomics

Audit platform and acquisition mode, instrument, search database, digestion rules, fixed/variable modifications, PSM/peptide/protein FDR, unique-peptide requirements, protein inference, quantification, normalization, batch effects, missingness mechanism and imputation, differential thresholds, multiplicity, pathway analysis, and targeted or experimental validation.

Do not treat transcript abundance as equivalent to protein abundance.

## Metabolomics

Audit targeted versus untargeted design, LC-MS/GC-MS/NMR platform, sample preparation, internal standards, pooled QC, injection order, peak detection/alignment, drift correction, missingness, normalization, scaling, metabolite-identification confidence, database version, unsupervised and supervised modeling, cross-validation, permutation testing, feature-selection thresholds, multiplicity, pathways, and targeted validation.

Check supervised-model overfitting and avoid accepting separation or a single importance metric as stable biomarker evidence.

## Multi-Omics

Audit whether samples are matched across omics, preprocessing by layer, early/intermediate/late integration, correlation versus joint modeling, network or latent-variable method, data splitting, feature selection, leakage, comparison with single-omics models, and independent validation.

Determine whether omics layers provide a coherent evidence chain or are merely displayed side by side and connected through selected candidates.
