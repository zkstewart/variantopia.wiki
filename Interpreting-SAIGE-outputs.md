# Interpreting SAIGE outputs

This page describes the output files of the [saige](saige) mode: the PC calibration of [saige calibrate](saige#saige-calibrate), and the association results of [saige gwas](saige#saige-gwas) along with their summary files from [saige summarise](saige#saige-summarise). Throughout, `<prefix>` should be equal to the value used when running `plink filter -o <prefix>`.

A summary of a `saige gwas` run is written to a `summarise` subdirectory. If you ran `saige gwas -o saige/pc2` then your output directory will look like below.

```
saige/pc2/                        # 'pc2' might tag your 'saige gwas --npcs 2' run
├── <prefix>.saige.txt            # association results of all tested variants
├── <prefix>.gwas.json            # the run's inputs and settings
├── <prefix>.pheno, .null.*, .sparseGRM.*
└── summarise/
    ├── <prefix>.summary.json     # summary settings, for re-running
    ├── <prefix>.manhattan.png    # step 1: plot
    ├── <prefix>.qq.png
    ├── <prefix>.top_hits.tsv
    ├── <prefix>.chrom_lambda.tsv
    ├── <prefix>.regions.tsv
    ├── <prefix>.plot.log
    ├── <prefix>.plot.sh          # re-makes the plots (e.g., as PDFs)
    ├── <prefix>.clumps           # step 2: clump
    ├── <prefix>.clumps.log
    ├── <prefix>.leads.tsv        # step 3: inspect
    ├── <prefix>.lead_families.tsv
    └── <prefix>.lead_genes.tsv   # step 4: annotate (optional)
```

## PC calibration (`saige calibrate`)

[saige calibrate](saige#saige-calibrate) fits a null model with each candidate set of PC covariates, tests the LD-pruned variants with it, and writes one row per PC set to `<prefix>.pc_calibration.tsv`:

| Column | Description |
|---|---|
| `TAG` | The PC set's name, as used for its null model log (e.g., `pc2` for the first 2 PCs) |
| `COVARIATES` | The PCs in the set, or `none` |
| `TAU` | The GRM variance component of the null model |
| `LAMBDA_GC` | The genomic inflation factor of the pruned variants' association test |
| `N_TESTED` | The number of pruned variants tested |
| `N_P_LT_1E-5` | The number of pruned variants with P < 1 × 10<sup>-5</sup> |
| `SUGGESTED` | `yes` for the suggested PC set, otherwise `no` |

`<prefix>.pc_calibration.png` plots `LAMBDA_GC` and `TAU` for each PC set.

### Choosing PCs with λ<sub>GC</sub>

λ<sub>GC</sub> is the median association statistic (as a 1-df χ<sup>2</sup>) divided by its expected median under no association (0.455). Because it is a median, a few true associations barely move it; it instead measures whether the bulk of the test statistics is inflated. The pruned variants are approximately independent and most have no effect on the trait, so their λ<sub>GC</sub> should be close to 1 once structure is modelled correctly:

- **λ<sub>GC</sub> above 1** means the statistics are inflated. Some sample structure that is correlated with the trait (e.g., families with different case rates, or sequencing batches) is not modelled by the GRM and covariates, and the test will give too many false positives.
- **λ<sub>GC</sub> below 1** means the statistics are deflated, and the test is conservative. A little deflation is common in small or unbalanced studies, and is less harmful than inflation.

The suggested PC set is the one with λ<sub>GC</sub> closest to 1, preferring fewer PCs on ties. It is worth reading the whole table rather than only that row, since the trend across PC sets is often more informative. For example, the calibration of a GWAS of 247 *Citrus* progeny from 7 related biparental families gave:

| TAG | TAU | LAMBDA_GC | N_P_LT_1E-5 |
|---|---|---|---|
| pc0 | 1.35 | 0.982 | 16 |
| pc1 | 1.32 | 0.972 | 11 |
| pc2 | 1.15 | 1.005 | 19 |
| pc5 | 1.00 | 1.049 | 25 |
| pc10 | 0.74 | 1.123 | 32 |
| pc15 | 0.37 | 1.211 | 73 |

Here, the GRM alone already controls most of the family structure (λ<sub>GC</sub> 0.98 with no PCs), and 2 PCs bring λ<sub>GC</sub> to 1. Adding further PCs *raises* λ<sub>GC</sub> while tau falls. This is typical of family data: PCs are fixed effects that absorb family-level genetic differences which the GRM would otherwise model, leaving the remaining relatedness under-modelled and the statistics inflated. More PCs are therefore not always more conservative; when λ<sub>GC</sub> rises as tau falls, the extra PCs are doing harm.

Other things to consider when choosing a PC set:

- **What the PCs capture.** A PC that tracks a single genomic region rather than genome-wide structure (see [PCA](Interpreting-PLINK-outputs#pca-plink-pca)) can remove a true association if it is used as a covariate, especially if it is associated with the phenotype.
- **Consistency.** Where several related analyses are run (e.g., the same samples against different reference genomes), using the same PC set for all keeps them comparable, even if it is not the suggested set for every one.
- **Sensitivity.** Running the GWAS again with a larger PC set (e.g., up to the elbow of the [scree plot](Interpreting-PLINK-outputs#plots)) shows whether its main results depend on the choice.

λ<sub>GC</sub> of the full set of variants tested by [saige gwas](saige#saige-gwas) is usually higher than that of the pruned variants, since the full set holds many variants in LD with any true locus. See [per-chromosome λ<sub>GC</sub>](#plots-and-regions-summarise-step-1) for how to interpret it.

### `N_P_LT_1E-5`

`N_P_LT_1E-5` counts the pruned variants with P < 1 × 10<sup>-5</sup>. It complements λ<sub>GC</sub> by describing the tail of the P value distribution rather than its median. With no associations, about `N_TESTED` × 10<sup>-5</sup> variants are expected to pass by chance (e.g., 10 spurious associations for a set of 10,000,000 variants tested).

- **A count above the chance expectation at every PC set** usually reflects true associations. Pruning thins variants, but does not remove those near an associated locus, and in family data LD extends over megabases, so a strong locus is tagged by many pruned variants. In the example, the 16–19 variants at 0–2 PCs largely tag the trait's major locus.
- **A count that drops sharply when a PC is added**, while λ<sub>GC</sub> barely changes, suggests that the PC captures an associated locus itself, rather than structure. That is, of course, bad; you are removing a real result by controlling the PC that describes it.
- **A count that rises along with λ<sub>GC</sub>** (as at 10 and 15 PCs in the example) is a symptom of inflation, rather than of new associations. This is also bad; you are inducing spurious associations by controlling for too much variance in the data, which gives any unmodelled variance the opportunity to rise above the noise as a false signal.

## Association results (`<prefix>.saige.txt`)

These are SAIGE's single-variant test results. See the [SAIGE documentation](https://saigegit.github.io/SAIGE-doc/docs/single_step2.html) for a full description. The key columns are:

| Column | Description |
|---|---|
| `CHR`, `POS`, `MarkerID` | The variant's location and ID |
| `Allele1`, `Allele2` | The REF and ALT alleles; `Allele2` is the *effect allele* that `BETA` and `AF_Allele2` refer to |
| `AC_Allele2`, `AF_Allele2` | The effect allele count (AC) and allele frequency (AF) among the samples in the model |
| `MissingRate` | The fraction of samples with a missing genotype |
| `BETA`, `SE` | The effect size of each copy of the effect allele (log odds ratio for a binary trait; trait units, or inverse normal transformed units, for a quantitative trait), and its standard error (SE) |
| `p.value` | The association P value |

Binary traits also have `AF_case` and `AF_ctrl` which indicate the effect allele's frequency in cases and controls. Herein, case and control refers to the originally encoded phenotypes within the `*.fam` file used by PLINK2. Segregating variants should have a higher allele frequency (AF) in one group relative to the other.

`N_case` and `N_ctrl` describe the number of samples that belong to either case or control group, which were genotyped at this variant position. The number of each group that were homozygous or heterozygous for this variant are then given as e.g., `N_case_hom` and `N_case_het`.

`Is.SPA` indicates whether the saddlepoint approximation was used, and `p.value.NA` is the P value without it. Quantitative traits instead have `N`, the number of samples tested.

## Run record (`<prefix>.gwas.json`)

A JSON record of the run, written by `saige gwas` and read by `saige summarise`. **This is primarily a technical detail for enabling program resume behaviour across analysis steps, so us humans don't need to think about this too much.**

| Field | Description |
|---|---|
| `variantopia`, `saige` | The variantopia version, and the SAIGE version and git commit |
| `basename` | `<prefix>` |
| `results`, `pheno`, `eigenvec` | The results, phenotype and PCA files, as a location (relative to the output directory) and size |
| `test`, `grm` | The tested and GRM filesets: their prefix, format and files (as locations and sizes); `grm` also records its number of variants |
| `traitType`, `traitSettings` | `binary` or `quantitative`, and the trait's settings (e.g., `invNormalize`). Records without a `traitType` are of a binary trait |
| `phenoColumn`, `pcs`, `pcTag`, `covarSNPs` | The phenotype column, the PCs and their tag (e.g., `pc2`), and the variants used as covariates |
| `settings` | The `--relCutoff`, `--grmMarkers`, `--minMAF` and `--minMAC` values |
| `samples`, `phenotype` | The number of samples in the model, and their phenotypes: `cases` and `controls` for a binary trait, or `mean`, `sd`, `min` and `max` for a quantitative trait |
| `tau`, `tauResidual` | The null model's GRM variance component, and its dispersion (fixed at 1 for a binary trait) or residual variance (for a quantitative trait) |
| `variantsTested` | The number of variants with results |

For a quantitative trait, `tau / (tau + tauResidual)` is the fraction of the trait's variance attributed to the GRM. If it is close to 1 (e.g., for a trait that differs mostly between families), the null model has little residual variance left, and rare variants confined to a few families can show spurious associations with implausibly large effects. The lead variant inspection described below helps to identify these.

## Plots and regions (summarise step 1)

`<prefix>.manhattan.png` plots each variant's -log<sub>10</sub>(P) along the genome, with three thresholds:

- the Bonferroni threshold (solid red line): 0.05 divided by the number of variants tested;
- the M<sub>eff</sub> threshold (dashed red line): 0.05 divided by the number of LD-pruned (GRM) variants, as an estimate of the effective number of independent tests. In family data, where LD extends over long distances, the Bonferroni threshold is very conservative;
- the suggestive threshold (dotted grey line), `--suggestive`.

`<prefix>.qq.png` plots the observed against the expected -log<sub>10</sub>(P), with the genomic inflation factor (λ<sub>GC</sub>) in its subtitle (as also for the Manhattan plot). Points following the diagonal until a tail of associations is expected; a whole-curve departure from the diagonal suggests inflation from confounding, or (in family data with a large-effect locus) whole chromosomes dragged into association with that locus.

`<prefix>.plot.sh` is a shell script that re-makes the plots, such as in PDF format (see [Re-making plots as PDFs](Interpreting-outputs#re-making-plots-as-pdfs)).

`<prefix>.plot.log` records the number of variants plotted, λ<sub>GC</sub>, the minimum P, each threshold and the number of variants passing it, the range of per-chromosome λ<sub>GC</sub>, and the number of associated regions.

`<prefix>.top_hits.tsv` lists the `--topN` variants with the smallest P values, as `ID`, `CHR`, `POS` and `P`.

`<prefix>.chrom_lambda.tsv` breaks the genome-wide λ<sub>GC</sub> down by chromosome, to help tell apart the two causes of an inflated λ<sub>GC</sub>. Inflation from confounding (e.g., under-modelled population structure) raises λ<sub>GC</sub> on every chromosome. In family data, a large-effect locus instead drags whole chromosome segments into association, as offspring inherit long haplotypes; this raises λ<sub>GC</sub> on the locus's own chromosome (and on any chromosome holding other loci or variants linked to it), while the others stay near 1. It is then expected that λ<sub>GC</sub> of the full variant set exceeds that of [saige calibrate](saige#saige-calibrate), and a GWAS conditioned on the locus's lead variant (with `--covarSNPs`) should bring its chromosome's λ<sub>GC</sub> back down. λ<sub>GC</sub> is noisy for chromosomes (or contigs) with few variants.

| Column | Description |
|---|---|
| `CHR` | The chromosome |
| `N_VARIANTS` | The number of variants tested on it |
| `LAMBDA_GC` | The chromosome's λ<sub>GC</sub> |
| `MIN_P` | Its smallest P value |
| `N_SIG` | The number of its variants passing the Bonferroni threshold |
| `N_SUGGESTIVE` | The number of its variants passing the suggestive threshold |

`<prefix>.regions.tsv` lists the associated regions. In family-based populations, LD from few meioses spreads an association across Mb-scale blocks, so suggestive variants are summarised as regions in which consecutive variants with P < `--suggestive` lie within `--regionGap` bp of each other. Regions are sorted by their lead P value:

| Column | Description |
|---|---|
| `CHR`, `START`, `END` | The region's chromosome, and the positions of its first and last suggestive variants |
| `N_VARIANTS` | The number of suggestive variants in the region |
| `LEAD_ID`, `LEAD_POS`, `LEAD_P` | The variant with the smallest P value in the region |
| `N_SIG` | The number of variants in the region passing the Bonferroni threshold |
| `SPAN_MB` | The region's length in Mb |

## Clumps (summarise step 2)

`<prefix>.clumps` is the PLINK2 `--clump` report of independent loci, one row per index variant. See the [PLINK2 documentation](https://www.cog-genomics.org/plink/2.0/postproc#clump) for a full description:

| Column | Description |
|---|---|
| `#CHROM`, `POS`, `ID`, `P` | The index variant |
| `TOTAL` | The number of other variants in its clump |
| `NONSIG`, `S0.05`, `S0.01`, `S0.001`, `S0.0001` | The numbers of clumped variants with P > 0.05, and P in (0.01, 0.05], (0.001, 0.01], (0.0001, 0.001], and ≤ 0.0001 |
| `SP2` | The IDs of the clumped variants |

Unlike regions, which are defined by position alone, clumps are defined by LD with an index variant, so one region can hold several clumps. However, clumping only considers variants within `--clumpKb` kb of each other, so it cannot detect variants in LD with an index variant on another chromosome; the lead variant inspection does this.

`<prefix>.clumps.log` is the PLINK2 log of the clumping.

## Lead variant inspection (summarise step 3)

The lead variant of a region and/or the index variant of clump are described within this file, sorted by P value. In many cases, a region's lead variant will also be the index variant of a clump; in such cases, their `SOURCE` is described as `region+clump`.

Each variant is inspected for evidence that helps tell a real association from an artefact. This requires manual inspection to determine, so consider the data detaild in this file as flags for indicating lead/index variants that deserve closer inspection.

### `<prefix>.leads.tsv`

One row per lead variant. The columns describing the phenotype depend on the trait type:

| Column | Description |
|---|---|
| `LEAD_ID`, `CHR`, `POS`, `P` | The lead variant |
| `SOURCE` | `region`, `clump`, or `region+clump` |
| `ALLELE1`, `ALLELE2`, `AF_ALLELE2`, `BETA`, `SE` | As in the SAIGE results; `ALLELE2` is the effect allele |
| **Binary traits:** `AF_CASE`, `AF_CTRL` | The effect allele's frequency in cases and controls |
| **Binary traits:** `ENRICHED_IN` | `cases` if the effect allele increases the odds of being a case (BETA > 0), or `controls`. Whether this is a risk or a protective allele depends on what your cases are |
| **Quantitative traits:** `MEAN_GENO0`, `MEAN_GENO1`, `MEAN_GENO2` | The mean phenotype of samples with 0, 1 and 2 copies of the effect allele (of the untransformed trait). A real additive effect should change steadily with the number of copies |
| **Quantitative traits:** `EFFECT` | `increases` or `decreases`: the direction of the effect allele's effect on the trait |
| `N_CARRIERS` | The number of samples in the model carrying the effect allele |
| **Binary traits:** `CARRIER_CASE_RATE`, `NONCARRIER_CASE_RATE` | The fraction of carriers, and of non-carriers, that are cases |
| **Quantitative traits:** `CARRIER_MEAN`, `NONCARRIER_MEAN` | The mean phenotype of carriers and non-carriers |
| `N_WINDOW`, `N_WINDOW_SUGGESTIVE` | The numbers of tested and suggestive variants within `--supportKb` kb of the lead (including itself) |
| `CARRIER_FAMILIES` | The families that carriers belong to, as `FID:carriers/size`, most carriers first |
| `ORIGIN` | The parents that carriers' effect alleles come from, across families (see `lead_families.tsv`) |
| `MENDEL_ERRORS`, `MENDEL_TESTED` | The numbers of offspring whose genotypes are impossible given their parents', and of offspring that could be checked |
| `LINK_STATUS`, `LINKED_TO`, `LINK_ROOT`, `LINK_R`, `LINK_R2`, `LINK_EMPIRICAL_P`, `LINK_P_ADJUSTED`, `CARRIER_OVERLAP`, `EXPECTED_OVERLAP` | LD with stronger lead variants on other chromosomes (see below) |

#### Local support

A real locus is usually supported by many variants: those in LD with its causal variant, across the haplotype that carries it. In family data, this support typically spans many kb to Mb. A lead with few suggestive variants around it (e.g., `N_WINDOW_SUGGESTIVE` of 1 or 2) is an isolated "tower" on a Manhattan plot. These can come from genotyping errors at a single site, or from reads mis-mapped from elsewhere in the genome, and deserve suspicion; this is especially so if they also have Mendelian errors, or are linked to another lead.

#### Mendelian errors

Where a family's parents are genotyped, an offspring's genotype must be one its parents could transmit (e.g., the offspring of two homozygous parents must all have the same heterozygous genotype). A parent without genotypes is assumed to be capable of transmitting either allele; in other words, no sex-linking or other genetic edge cases are considered. A small number of errors is expected from genotyping errors at a single site. A large fraction (e.g., more than 5% of `MENDEL_TESTED`) suggests that the variant's genotype calls are unreliable. Common causes are a parent's genotype being miscalled, hemizygosity (a deletion on one haplotype, making heterozygotes appear homozygous), presence-absence variation, or reads from a paralogous sequence being mapped to the variant. These can still produce a real association signal (e.g., a lead tagging a structural variant at the causal locus), but the lead's genotypes should then not be taken at face value.

#### Linked leads

Variants on different chromosomes should be inherited independently, so their genotypes should be nearly uncorrelated. A lead that is strongly correlated with a stronger lead on another chromosome may only be associated *because* of that correlation, rather than being a locus in its own right. This is what you would see if reads from the stronger locus mis-map to paralogous or rearranged sequence on another chromosome (common in genomes with many rearrangements), or if the reference genome assembly misplaces sequence.

Not all LD between chromosomes is an artefact, though: in a small number of families, unlinked variants can be correlated by chance or by family structure. How much LD unlinked variants share is estimated from the r<sup>2</sup> between 2,000 randomly selected LD-pruned (GRM) variants on different chromosomes, in the samples of the null model. If most of the GRM variants were not tested, as happens when the tested markers are a different kind to the GRM's (see [Testing CNVs and other non-SNP markers](saige#testing-cnvs-and-other-non-snp-markers)), the null distribution is instead estimated from 2,000 randomly selected tested variants, and the log says so. The log reports the median, 99% and 99.99% quantiles of this null distribution.

For each lead, the stronger lead on another chromosome with the highest r<sup>2</sup> is found:

| Column | Description |
|---|---|
| `LINK_STATUS` | `top` for the strongest lead; `independent` if its strongest r<sup>2</sup> is not unusual; `linked` if it is unusual (see below), and its chain of links leads to another chromosome; `own-chromosome` if it is unusual, but its chain of links leads back to its own chromosome; `monomorphic` if it has no variation in the samples tested |
| `LINKED_TO` | The stronger lead with the highest r<sup>2</sup>; in the simplest scenario, the variant this is *linked to* should be the **actual** variant to focus on, with the variant of this table row being a 'ghost' variant |
| `LINK_ROOT` | The first lead in the chain of links (`LINKED_TO`, then its `LINKED_TO`, and so on) that is not itself linked: the locus this lead appears to be a ghost of |
| `LINK_R`, `LINK_R2` | The correlation, and r<sup>2</sup>, between the two leads' effect allele dosages |
| `LINK_EMPIRICAL_P` | The fraction of the null distribution with an r<sup>2</sup> at least as high |
| `LINK_P_ADJUSTED` | `LINK_EMPIRICAL_P` multiplied by the number of stronger leads compared (Bonferroni adjustment), capped at 1 |
| `CARRIER_OVERLAP` | The fraction of this lead's effect allele carriers that also carry the `LINKED_TO` lead's allele in coupling with it (its effect allele if `LINK_R` is positive; otherwise its other allele) |
| `EXPECTED_OVERLAP` | The fraction of all samples carrying that allele: the overlap expected if the two leads were independent |

With `--linkR2 auto` (the default), a lead is linked if `LINK_P_ADJUSTED` < 0.05. With a number for `--linkR2`, a lead is linked if `LINK_R2` is at least that number.

Links are followed to their root because a ghost of a locus can itself be stronger than other ghosts of that locus. For example, a lead on chromosome 8 may be most strongly correlated with a ghost on chromosome 4, which is itself a ghost of another lead on chromosome 8. Following the chain shows that the lead belongs with its own chromosome's locus, so it is called `own-chromosome` rather than `linked`. Leads on the same chromosome as their root cannot be judged this way: LD between distant variants on one chromosome is expected in families, so `own-chromosome` leads may be part of a real locus, or ghosts on the same chromosome as it.

A linked lead with a `CARRIER_OVERLAP` near 1 and a much lower `EXPECTED_OVERLAP` has carriers that are almost all carriers of the other lead's allele, as expected of a ghost. The most direct way to confirm that linked leads are ghosts is a conditional analysis: re-run [saige gwas](saige#saige-gwas) with the root lead given to `--covarSNPs`. Ghosts should lose their association, while independent loci should keep it.

### `<prefix>.lead_families.tsv`

One row per lead variant and family (samples with the same FID, or the same parents if the fileset has no FIDs). Samples whose FID is their own IID (e.g., a founder parent recorded in its own family) appear as families of one sample.

| Column | Description |
|---|---|
| `LEAD_ID`, `FID` | The lead variant and family |
| `N` | The number of the family's samples in the model |
| **Binary traits:** `N_CASES` | The number of samples that are cases |
| **Quantitative traits:** `MEAN` | The mean phenotype of samples that are cases |
| `N_CARRIERS` | The number carrying the effect allele |
| **Binary traits:** `CARRIER_CASES`, `CARRIER_CASE_RATE`, `NONCARRIER_CASE_RATE` | The number of carriers that are cases, and the fraction of carriers and of non-carriers that are cases |
| **Quantitative traits:** `CARRIER_MEAN`, `NONCARRIER_MEAN` | The mean phenotype of carriers and non-carriers |
| `PAT`, `MAT` | The family's parents: the most common pair of recorded parents among its samples |
| `PAT_GENOTYPE`, `MAT_GENOTYPE` | The parents' effect allele dosages (0, 1 or 2), if they are genotyped |
| `ORIGIN` | The parent(s) carrying the effect allele; `none` if neither carries it; or, if only one parent is genotyped and it does not carry it while offspring do, the other parent suffixed with `(inferred)` |
| `LINEAGE` | For each carrying parent, its effect allele traced back through its own genotyped parents that carry it (e.g., `plantA<plantB`, meaning that plantA inherited it from plantB); where both of a sample's parents carry it, the chain ends with both (e.g., `<PAT\|MAT`) |
| `MENDEL_ERRORS`, `MENDEL_TESTED` | As in `leads.tsv`, for the family's offspring of its parents |

The parent columns are `.` if no family has a genotyped parent.

Comparing families helps to interpret a lead. A real effect should be seen within families: carriers and non-carriers of the same family should differ in their phenotype in the direction of the effect. An association driven by only one or two families, or one that disappears within families, may instead reflect differences between families.

A lead whose effect allele comes from one parent in some families, but whose effect is only seen in those families, may merely tag a haplotype of that parent rather than being causal itself. Alternatively, it may reflect a haplotype of the parent whose inheritance *is causal*.

In short: there is a lot of data here which can be used to explain why a variant may or may not be important, and it requires careful interpretation.

## Lead variant genes (summarise step 4)

`<prefix>.lead_genes.tsv` lists the genes within `--radius` bp of each lead variant (or of those with P < `--annotateP`), nearest first. Each gene is represented by its longest isoform. A lead with no gene within the radius has a single row with `.` gene values.

| Column | Description |
|---|---|
| `LEAD_ID`, `CHR`, `POS`, `P`, `SOURCE` | The lead variant, as in `leads.tsv` |
| `GENE_ID`, `TRANSCRIPT_ID` | The gene, and its longest isoform |
| `SEQID`, `STRAND`, `GENE_START`, `GENE_END` | The gene's location in the GFF3 |
| `DISTANCE` | The distance (bp) from the lead to the gene: 0 within the gene, negative upstream of it, and positive downstream of it (relative to the gene's strand) |
| `LOCATION` | `exon` or `intron` (within the longest isoform), `genic` (within a gene without exon models), `upstream` or `downstream` |
| `NEAREST` | `yes` for the gene(s) nearest the lead |
| `BEST_HIT`, `GENE_NAME`, `TAXON`, `PCT_ID`, `EVALUE` | The first BLAST hit of the gene in the annotable: its accession, gene name, taxon, percentage identity and E-value |
| `GO` | The gene's GO terms in the annotable |

In family data, an associated region often spans Mb and holds many genes, so the genes nearest a lead are candidates only. Genes with functions plausibly related to the trait, near leads that are well supported and not linked to another locus, are the most promising.

## Summary settings (`<prefix>.summary.json`)

A JSON record of the summary's settings, used when `saige summarise` is re-run (see [Re-running a summary](saige#re-running-a-summary)). **As with the other `.json` this is not necessarily for human interpretation, and is used to enable program behaviour.**

- `options`: the settings of the latest summary. Annotation file locations are recorded relative to the `summarise` directory.
- `steps`: for each step that has run, its `params` (the settings it depends on, including the variantopia version and the record of the results file), its `outputs`, and for the inspect step, its `results` (the size and quantiles of the null r<sup>2</sup> distribution, and the numbers of leads linked and with Mendelian errors).
