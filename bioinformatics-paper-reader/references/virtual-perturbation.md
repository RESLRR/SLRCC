# Virtual Knockout and Computational Perturbation Audit

First classify the actual perturbation framework; do not treat virtual knockout as one method.

## Single-Cell or Regulatory-Network Perturbation

Audit participants, cells, cell types, input state, network construction, edge direction, perturbation implementation, control, effect score, null model, significance, donor robustness, cell-type specificity, independent data, and real perturbation validation. Record the exact tool, model, version, parameters, and training or reference data.

## Constraint-Based Metabolic Perturbation

Audit model name/version, organism or tissue specificity, medium, environmental constraints, reaction bounds, objective, gene-protein-reaction rules, single/multiple knockout, essentiality threshold, alternate optima, flux variability, and experimental constraints.

## Foundation or Deep-Learning Perturbation

Audit pretrained model/version, training corpus, domain coverage, zero-shot versus fine-tuning, cell/gene representation, train-test overlap, out-of-distribution risk, benchmark against real perturbations, and seed or model stability.

## Evidence Boundary

Separate model-predicted importance, predicted post-knockout state, observed experimental perturbation, and disease causality. Computational perturbation is not experimental validation.
