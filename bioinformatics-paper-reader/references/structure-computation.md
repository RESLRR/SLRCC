# Network Pharmacology and Structural Computation Audit

Apply only to confirmed network-pharmacology, docking, screening, or simulation modules.

## Network Pharmacology

Audit compound sources, database versions and dates, component filters, predicted drug targets, disease-gene sources and search terms, identifier normalization, intersections, PPI organism/confidence, network software, topology filters, enrichment background and multiplicity, candidate selection, and support from real omics or experiments.

Database membership, predicted targets, network centrality, and enrichment do not establish expression, binding, disease causality, or pathway regulation.

## Docking and Virtual Screening

Audit receptor source, PDB ID or predicted model, resolution, chain/domain, missing residues, water/ions/co-crystal ligand, protonation, ligand states, charges, minimization, software/version, binding site, grid center/size, search intensity, flexibility, poses, scoring, thresholds, and hit selection.

Check redocking and RMSD, known controls, decoys, rescoring, consensus scoring, visual inspection, library source/size, structure standardization, property and PAINS filters, ADMET, stage-wise attrition, and experimental validation.

Docking scores and poses are model-dependent predictions, not proof of binding or efficacy.

## Molecular Dynamics

Audit engine/version, protein and ligand force fields, charge method, water model, box, ions, protonation, minimization, NVT/NPT, temperature, pressure, coupling, timestep, constraints, cutoffs, PME, production length, independent replicates, trajectory interval, periodic-boundary handling, alignment, convergence, and uncertainty.

Explain only the trajectory or energy analyses actually reported and used for conclusions. A plateau in one short trajectory does not prove binding stability, and approximate free-energy calculations do not replace binding experiments.

## Combined Evidence

Determine whether network prediction, docking, screening, and simulation add independent evidence or repeatedly carry forward the same preselected target and favorable assumptions.
