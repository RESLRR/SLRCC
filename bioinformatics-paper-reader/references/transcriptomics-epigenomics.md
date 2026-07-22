# Transcriptomic, Spatial, and Chromatin Audit

Apply only to confirmed modules. Teach from the paper's actual workflow and figures.

## Bulk Transcriptomics

Audit raw reads versus matrices, RNA-seq versus array, QC, alignment or pseudoalignment, count/TPM/FPKM units, low-expression filtering, normalization, design matrix, pairing, batch effects, differential model, fold-change and FDR thresholds, enrichment, WGCNA, deconvolution, candidate filtering, and external validation.

## Single-Cell Transcriptomics

Audit participant and library counts, cells per participant, platform, reference, gene/UMI thresholds, mitochondrial/ribosomal/hemoglobin fractions, doublets, ambient RNA, normalization, variable features, integration, dimensions, neighbors, resolution, embedding, annotation evidence, subclustering, differential analysis, donor effects, pseudobulk, cell proportions, trajectory, velocity, regulation, communication, and pathway scoring.

Treat participant-level independence and pseudoreplication as central. Do not accept many cells as many biological replicates.

## Spatial Transcriptomics

Audit platform, spot versus cell resolution, participants and sections, histology alignment, QC, spatial domains, spatially variable features, deconvolution, single-cell reference mapping, neighborhoods, co-occurrence, ligand-receptor analysis, section integration, participant reproducibility, and pathology support.

Spatial proximity alone does not establish functional communication.

## ATAC, scATAC, and Multiome

Audit alignment, duplicates, mitochondrial reads, insertion periodicity, TSS enrichment, FRiP, blacklist removal, peak calling, peak threshold, consensus peaks, differential accessibility, motifs, chromVAR, footprinting, peak-to-gene links, gene activity, dimensional reduction, RNA-ATAC mapping, and joint modeling.

Keep motif presence, motif enrichment, accessibility, inferred regulator activity, and actual binding as distinct evidence types.
