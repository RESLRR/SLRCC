# Machine Learning and Biomarker Modeling Audit

Apply when machine learning, statistical learning, deep learning, feature selection, or predictive biomarker modeling is present.

Details to check in the paper

- task type, target, prediction horizon, label definition, and analysis unit;
- participants, samples, events, features, class balance, and effective sample size;
- train/validation/test/external sets, split timing, participant-level grouping, and random seed;
- preprocessing, missingness, normalization, batch correction, and feature selection timing;
- algorithm, implementation, version, hyperparameters, search space, tuning, cross-validation, and nested validation;
- imbalance handling and probability threshold selection;
- discrimination, calibration, uncertainty, decision utility, and external or temporal validation;
- model explanation, feature stability, released code, model weights, and deployable preprocessing.

Audit leakage from preprocessing or feature selection before splitting, repeated use of validation data, cells from one participant crossing splits, optimistic model selection, small-sample high-dimensional overfitting, and selective reporting.

If algorithms only select genes or features, call the result algorithm-assisted feature selection rather than a clinical prediction model. Feature importance or explanation is not causal evidence.
