# Interpreting PLINK outputs

This page describes how to interpret the diagnostic outputs of the [plink](plink) mode's [pca](plink#plink-pca) and [king](plink#plink-king) sub commands, which check a dataset's structure and pedigree before a GWAS. The format of each file is described on the [plink](plink) page.

Examples are taken from a GWAS of 247 *Citrus* progeny from 7 biparental families (FID 0–6), 5 of which share one parent, with the parents also genotyped.

## PCA (`plink pca`)

A principal component analysis (PCA) models variation in genomic data, with each 'trend' in the data being modelled as a separate principal component (PC). For each PC, a sample is given a score (in `<prefix>.pca.eigenvec`) which measures their overall similarity; more similar scores cluster together. Every SNP is also given a loading (in `<prefix>.pca.eigenvec.var`), which describes how strongly the SNP's genotypes contribute to that PC. In other words, the loading can be considered to be a measurement of how 'important' that SNP is for explaining the 'trend' that the PC is capturing.

In a population of unrelated individuals, the top PCs usually reflect ancestry. For an example with Citrus, organisms which derive more genetic ancestry from pummelo would separate from those with ancestry tied instead to mandarin or desert lime. Or in other words, the top PCs would likely model subtle differences in allele frequencies tied to a distant but shared past.

In a family-based population, the top PCs would instead reflect their parentage. Siblings share approximately half of their genome with each other, and that has a powerful influence on what alleles they will share in common. Hence, we should expect the first PCs to separate family membership through a recently shared past.

### Plots

`<prefix>.pca.scree.png` shows the eigenvalue (the variance explained) of each PC. PCs before the "elbow", where the eigenvalues level off, capture most of the structure; those after it mostly capture noise. In a dataset of *k* families, up to *k* − 1 PCs can be needed to separate all of them. However, families sharing a parent are less distinct, which means this rule-of-thumb may not apply.

`<prefix>.pca.pcs.png` plots pairs of PCs (1 vs 2, 3 vs 4, ...), coloured by family and shaped by phenotype. Things to look for:

- **Families forming clusters.** Full siblings should cluster together, and families that share a parent should lie closer to each other than to unrelated families. Where parents are included in the PCA, offspring should lie roughly between their two parents.
- **A sample within another family's cluster.** This suggests that the sample is mislabelled, or that its recorded family is wrong. Check its kinship with its recorded parents (see [KING](#king-plink-king)).
- **A sample between clusters.** This suggests a sample made of mixed DNA (contamination), or a recorded parent that is wrong. A contaminated sample usually also has an unusually high heterozygosity rate (`HET_RATE` from [plink qc](plink#plink-qc)).
- **Outliers on a single PC, or samples drawn towards the origin.** These are often low-quality samples with many missing genotypes (`F_MISS` from [plink qc](plink#plink-qc)), rather than genuinely different ones.
- **Phenotype separating along a PC.** Consider a scenario where two families are in a dataset, and these families have different proportions of case and control individuals. We *want* the first PC to separate these families into clusters at the left and right ends of the PC; that way, we can control for that family structure by using the PC as a covariate. However, if we were to look at their phenotypes, we'd see that we've also inadvertently clustered cases and controls at opposite ends of the PC as well (through their imbalanced occurrence in each family). Accounting for that PC as a covariate *would* remove the family structure, but it would *also* remove true associations with the case/control phenotype.

### Summary table

`<prefix>.pca.summary.tsv` describes each PC:

| Column | Description |
|---|---|
| `PC` | The PC number |
| `EIGENVAL`, `PCT_VAR` | Its eigenvalue, and the approximate percentage of variance it explains (relative to the computed PCs) |
| `FAMILY_R2` | The R<sup>2</sup> of the PC scores explained by family (FID) membership |
| `PHENO_P` | The P value of an association between the PC scores and a binary phenotype (from logistic regression) |
| `MAX_CHR`, `MAX_CHR_SHARE` | The chromosome holding the largest share of the PC's squared loadings, and that share |
| `TOP1PCT_SHARE` | The share of the PC's squared loadings carried by the top 1% of SNPs |

A PC with a high `FAMILY_R2` describes family structure, which is what GWAS covariates are meant to adjust for. A PC with a low `FAMILY_R2` may describe structure within families, a single locus, or noise. Hence, we'd generally prefer to only use a PC as a covariate if it has a high `FAMILY_R2` value.

The loading columns describe how evenly a PC is spread across the genome. For a PC driven by genome-wide structure, `MAX_CHR_SHARE` should be close to the share of SNPs on the largest chromosome, and `TOP1PCT_SHARE` is about 0.1 (as expected when loadings are approximately normally distributed). A PC with a much higher `TOP1PCT_SHARE` or `MAX_CHR_SHARE` is concentrated in a few SNPs or one chromosome.


--

The loading columns describe whether a PC reflects variation across the whole genome or in one place.

A PC that separates families is spread across the genome. Each parent passes one of its two copies of every chromosome to its offspring, so families with different parents differ at loci on every chromosome. Many SNPs genome-wide each contribute a little to the PC, and none dominate.

A PC can instead be concentrated in one region. Some regions carry two or more distinct versions (haplotypes) that differ at many SNPs at once, such as an inversion, an introgressed segment, a region of suppressed recombination, or a large-effect locus. In family data, LD extends over megabases, so many of these SNPs survive pruning. They all record the same thing (which version of the region each sample carries), and PCA can form a PC around them.

PCA does not see the phenotype. But if a PC forms around the trait locus itself, its scores amount to each sample’s genotype at that locus, and the PC will be associated with the phenotype (a small/significant `PHENO_P`). Using it as a GWAS covariate would remove the true association being looked for; obviously, this is *not* what we want to do.

Two columns help to distinguish the patterns:

- `TOP1PCT_SHARE` is the share of the PC carried by its strongest 1% of SNPs. When many SNPs each contribute a little, this is about 0.1; this is what we expect for a PC associated with genome-wide structure. Values well above that mean a few SNPs dominate the PC; this is suggestive of a true and important SNP associated with a phenotype.
- `MAX_CHR_SHARE` is the share of the PC carried by its strongest chromosome (MAX_CHR). For a PC spread across the genome, it is about that chromosome’s share of the SNPs (e.g., 0.16 for a chromosome holding 16% of them). Higher values mean the PC is concentrated on that chromosome, which is suggestive of a true association rather than genome-wide population structure.

A concentrated region spanning only a few megabases changes a whole chromosome’s share only a little, so `MAX_CHR_SHARE` is less sensitive than `TOP1PCT_SHARE`. Use both columns as flags, and confirm with the loadings plot, where a concentrated PC appears as a tower of neighbouring SNPs.

### Loadings

`<prefix>.pca.loadings.png` plots each SNP's absolute loading along the genome for the first PCs. Three patterns are common:

- **An even band across all chromosomes.** The PC describes genome-wide structure, such as differences between families. This is the expected pattern for PCs used as covariates.
- **A tower of many neighbouring SNPs in one region.** The PC describes a single haplotype block, such as an inversion, an introgression, a region of suppressed recombination, or a large-effect locus. A PC like this should be avoided as a covariate, especially if its region overlaps a GWAS association.
- **A few isolated SNPs standing above the band.** A handful of SNPs, scattered rather than neighbouring, with larger loadings than the rest. These are discussed below.

#### Isolated high-loading SNPs

A PC's loadings sometimes form an even band, except for a handful of SNPs standing above it. These are scattered across one or more chromosomes, rather than clustered as a tower. They are often concentrated on one PC, with few or none on others. There are two broad explanations.

**Family-informative SNPs.** These SNPs separate the families that a PC contrasts unusually cleanly. Consider two families that share one parent, A × B and A × C. At a SNP where A is heterozygous, B is homozygous and C is heterozygous, the offspring of A × B fall into two genotype classes in a 1:1 ratio, with one homozygote absent. The offspring of A × C fall into all three classes in a 1:2:1 ratio. A SNP like this differs in its genotype distribution between the two families, so it contributes strongly to a PC that contrasts them. SNPs like these are usually:

- common, since both alleles must be present in the parents, and well called;
- inherited in Mendelian ratios within each family, but in different ratios between families;
- in LD with each other, even when they are megabases apart or on different chromosomes.

That last point may seem surprising, since LD between distant loci is not expected in a large, randomly mating population. But in a dataset of a few large families, family membership alone correlates the genotypes of any loci whose parental genotypes differ in the same way between families. LD pruning only removes LD within its windows, so these SNPs survive pruning. Each PC contrasts a different grouping of families, so SNPs that separate the families contrasted by one PC need not load strongly on another. A chromosome with more of these SNPs than others may carry longer haplotypes that differ between the parents, such as in a region of low recombination.

**Genotyping artefacts.** Some high-loading SNPs are errors, such as from reads of paralogous or rearranged sequence mapping to the same locus. Signs of this are SNPs that:

- are heterozygous in nearly all samples;
- have unusually high missingness;
- show genotypes inconsistent with their parents' (Mendelian errors).

An artefact like this can still follow a family's haplotype, if the paralogous sequence is inherited from one parent, so it can also load on a family PC.

Either way, isolated SNPs are usually harmless to the PC. They carry only a small share of its variance, so a PC with a low `TOP1PCT_SHARE` still describes genome-wide structure and remains suitable as a covariate. To tell the two explanations apart, extract the SNPs (e.g., with [plink filter](plink#plink-filter)) and examine their genotype counts within each family. Artefacts are more of a concern for the GWAS itself than for the PCA, since they can produce spurious associations; see [Linked leads](Interpreting-SAIGE-outputs#linked-leads).

## KING (`plink king`)

### Kinship coefficients

KING estimates the kinship coefficient (φ) of each pair of samples: the probability that an allele drawn at random from one sample is identical by descent (IBD, inherited from a shared ancestor) with an allele drawn at random from the other at the same position. A parent and its offspring share exactly one allele IBD at every position, giving φ = 0.25. Each further step of relationship roughly halves φ. KING groups pairs into degrees of relationship:

| Degree | Expected φ | KING range | Relationships |
|---|---|---|---|
| Duplicate | 0.5 | > 0.354 | The same individual sequenced twice, identical twins, or clones (e.g., a vegetatively propagated cultivar, or a nucellar seedling, which develops from maternal tissue rather than a fertilised embryo) |
| 1st degree | 0.25 | 0.177–0.354 | Parent and offspring, and full siblings |
| 2nd degree | 0.125 | 0.0884–0.177 | Half siblings, grandparent and grandchild, and an offspring and its parent's full sibling |
| 3rd degree | 0.0625 | 0.0442–0.0884 | First cousins, half siblings of a parent, and great-grandparents |
| Unrelated | 0 | < 0.0442 | No recent shared ancestry |

In practical terms, the kinship heatmap (`<prefix>.king.heatmap.png`) of a set of biparental families should show:

- 1st-degree blocks of full siblings within each family, and between each offspring and its two parents;
- 2nd-degree blocks between families that share one parent (half siblings);
- weaker (3rd degree or less) relatedness between families whose parents are themselves related, or zero between families with unrelated parents.

Parent-offspring pairs and full siblings are both 1st degree, but differ in IBS0, the fraction of SNPs where the pair share no allele (are opposite homozygotes). A parent and its offspring always share an allele, so their IBS0 is about 0 (up to genotyping errors), whereas full siblings can inherit different alleles from both parents, so their IBS0 is greater than 0.

KING-robust estimates assume outbred individuals. However, inbred or closely related parents raise the estimates, so 1st-degree pairs may sit above 0.25.

### Failed pedigree checks

`<prefix>.king.pedigree_check.tsv` gives a pair a `FAIL` status when its kinship falls below `--minKinship` (by default 0.177, the lower bound of 1st degree). What a failure means depends on its pattern:

- **One offspring fails against one parent, and passes against the other.** The recorded parent is likely wrong, such as from a mislabelled cross or pollen contamination, while the other parent is right. If the true parent is genotyped, it is likely to be the `BEST_CANDIDATE`, with a 1st-degree `BEST_KINSHIP` and an IBS0 near 0. A 2nd-degree best candidate is more likely a relative of the true parent, or a half sibling, meaning the true parent is not in the dataset.
- **One offspring fails against both parents.** The sample is likely mislabelled or swapped, and belongs to another family. Its best candidate, and where it clusters in the heatmap and PCA, help to show where it belongs. If it is related to no one, it may come from outside the study, or be a sample whose DNA or genotypes are poor; check its `F_MISS` and `HET_RATE` with [plink qc](plink#plink-qc).
- **One parent fails against many or all of its offspring.** The problem is more likely with that parent than with each offspring. The parent's sample may be mislabelled, of the wrong accession, or of poor quality. It may also come from how the data were made. In an analysis previously performed by the author of variantopia, every pair passes the kinship check when variants are called against the reference genomes of two other *Citrus* species. But when they are called against a haplotype assembly of the shared parent itself, all 236 of that parent's offspring fail against it. Against its own assembly, that parent is called heterozygous at only 0.4% of SNPs (compared with 18% against the other references); this was the result of mapping reads against both haplotypes, which leads almost all variant calls to be the homozygous reference allele (where in reality they may be heterozygous, but the other haplotype's reads mapped to that haplotype assembly!). KING-robust divides by the heterozygosity of the less heterozygous sample, so this produces kinships far below 0, down to about −2. In short: the method of mapping data using a diploid assembly confused the KING methodology and resulted in unreliable kinship calculation.
- **Many pairs fail, with no consistent pattern.** Kinship estimates are probably biased across the dataset, rather than the pedigree being wrong. Genotyping errors from low-depth calls inflate IBS0 and deflate kinship. Compare each pair with the reported median kinship and IBS0 of all recorded pairs, as a baseline for what a true pair looks like in your data. Estimating kinship from LD-pruned, well-called SNPs (with `--extract`) also helps.

A kinship above 0.354 against a recorded parent (in the duplicate range) also deserves attention, even though it passes the check. The offspring may be a clone of that parent, such as a nucellar seedling, or the result of self-pollination. A nucellar seedling has about the same heterozygosity as its parent, while a selfed offspring has about half of it.
