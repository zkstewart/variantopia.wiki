# saige

`variantopia.py saige` mode has `3` sub commands at this time. They run a single-variant genome-wide association study (GWAS) with [SAIGE](https://saigegit.github.io/SAIGE-doc/), which fits a generalised linear mixed model with a genetic relationship matrix (GRM) to account for relatedness. This makes it suited to datasets of related samples, such as biparental families. Both binary (case/control) and quantitative traits can be analysed.

```
usage: variantopia.py saige [-h] [-v] {calibrate,gwas,summarise} ...

positional arguments:
  {calibrate,gwas,summarise}
    calibrate           Calibrate the number of PC covariates by lambda GC
    gwas                Single-variant GWAS of a binary or quantitative trait
    summarise           Plot, clump, inspect and annotate the results of 'saige gwas'

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
```

The inputs are prepared with [plink](plink) mode: a fileset of the variants to test (from [plink filter](plink#plink-filter)), an LD-pruned fileset for the GRM (from [plink prune](plink#plink-prune)), and a PCA of the pruned fileset (from [plink pca](plink#plink-pca)). The phenotype is read from the tested fileset's sample information (e.g., the `PHENO1` column of a `.psam`, which [vcf to plink](vcf#vcf-to-plink) takes from its `.fam` file).

A typical workflow is:

```
python variantopia.py saige calibrate -i prefix.pruned -if pgen -e pca/prefix.pruned.pca.eigenvec -o calibration --pcSets 0 1 2 3 5 10
python variantopia.py saige gwas -i prefix.qc -if pgen -g prefix.pruned -gf pgen -e pca/prefix.pruned.pca.eigenvec -o saige/pc2 --npcs 2
python variantopia.py saige summarise -i saige/pc2
```

See [Interpreting SAIGE outputs](Interpreting-SAIGE-outputs) for a description of the output files.

## Running SAIGE

SAIGE is run with the R scripts (`createSparseGRM.R`, `step1_fitNULLGLMM.R` and `step2_SPAtests.R`) of a SAIGE source checkout, using an Rscript whose R library has the matching SAIGE package installed. By default, variantopia uses its own `external/SAIGE` git submodule (then the `$SAIGEDIR` environment variable), and the Rscript of the [pixi](https://pixi.sh/) environment within it (then `Rscript` in your system PATH). See [Installing variantopia](Installing-variantopia) for how to set this up. `--saigeDir` and `--saigeRscript` can point to a different checkout and R installation.

The `calibrate` and `gwas` sub commands share the following arguments:

`-e` is the PLINK2 `.eigenvec` file of the PCA whose PCs are used as covariates.

`--phenoColumn` is the sample information column holding the phenotype; by default, it is the first column that is not an ID, parent or sex column (e.g., `PHENO1`).

`--traitType` is the type of the phenotype:
- `binary` (the default): the phenotype must use PLINK coding, being `1` for controls and `2` for cases, with `0` or `-9` as missing. It is tested with a logistic mixed model, using the saddlepoint approximation (SPA) and a Firth-corrected effect size for variants with P < 0.05.
- `quantitative`: the phenotype must be numeric, with `-9` as missing (unlike binary traits, `0` is a valid value). It is tested with a linear mixed model. By default, SAIGE first applies an inverse normal transformation to the trait, making the test robust to a skewed trait distribution; provide `--noInvNormalize` to fit the trait as it is. Check the null model's variance components, which are reported and recorded in the [run record](Interpreting-SAIGE-outputs#run-record-prefixgwasjson): if the GRM accounts for nearly all of the trait's variance (e.g., for a trait that differs mostly between families), rare variants confined to a few families can show spurious associations with implausibly large effects.

`--relCutoff` and `--grmMarkers` control the sparse GRM: relatedness below `--relCutoff` is set to 0, and `--grmMarkers` randomly selected variants (or all variants of the GRM fileset, if fewer) are used to estimate it. The null model itself is fitted with the full (dense) GRM of the pruned variants, leaving one chromosome out (LOCO) so that a variant's own chromosome does not absorb its association.

`--minMAF` and `--minMAC` set the minimum minor allele frequency and count of the variants tested.

`--threads` sets the threads used for PLINK2, the sparse GRM and the null model. `--jobs` sets the number of chromosomes tested in parallel; each job needs its own memory (about 2.5 GB for 250 samples), so it should be set with your available memory in mind.

SAIGE fixes its random seed, but its null model fit is not bit-for-bit reproducible: re-running an analysis with the same inputs and settings gives equivalent rather than identical results. For example, re-running a GWAS of 247 samples and 8 million variants changed tau in its 7th significant figure, and P values by at most 0.0001 on the -log<sub>10</sub> scale, with the same variants passing each significance threshold.

## saige calibrate

The `saige calibrate` mode helps choose the number of PCs to use as GWAS covariates, by fitting a null model with each candidate set of PCs and testing the LD-pruned variants with it.

```
usage: variantopia.py saige calibrate [-h] [-v] -e EIGENVECFILE [--phenoColumn PHENOCOLUMN] [--traitType {binary,quantitative}]
                                      [--noInvNormalize] [--relCutoff RELCUTOFF] [--grmMarkers GRMMARKERS] [--minMAF MINMAF]
                                      [--minMAC MINMAC] [--threads THREADS] [--jobs JOBS] [--mem MEMORY] [--tmpDir TMPDIR]
                                      [--keepTmp] [--plink2 PLINK2] [--saigeDir SAIGEDIR] [--saigeRscript SAIGERSCRIPT]
                                      -i PLINKPREFIX -if {pgen,bgen,bed} -o OUTPUTDIRECTORY --pcSets PCSETS [PCSETS ...]
                                      [--title TITLE] [--rscript RSCRIPT]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -e EIGENVECFILE       PLINK2 .eigenvec file of the PCA (e.g., from 'plink pca')
  -i PLINKPREFIX        Prefix of LD-pruned PLINK files (e.g., from 'plink prune'), used for both the GRM and as the variants to
                        test
  -if {pgen,bgen,bed}   Specify the input PLINK file type
  -o OUTPUTDIRECTORY    Location to write the calibration table, plot and logs
  --pcSets PCSETS [PCSETS ...]
                        Specify the candidate PC covariate sets; an integer N means the first N PCs (0 for none), and a comma-
                        separated list means those PCs (e.g., '0 1 2 3 5 1,2,4', or '3,' for PC3 alone)

optional arguments:
  --phenoColumn PHENOCOLUMN
                        Optionally, specify the sample information column holding the phenotype; default is the first phenotype
                        column (e.g., PHENO1)
  --traitType {binary,quantitative}
                        Optionally, specify the type of the phenotype: 'binary' (PLINK coding of 1 = control, 2 = case, with 0
                        or -9 as missing), tested with a logistic mixed model, or 'quantitative' (numbers, with -9 as missing),
                        tested with a linear mixed model; default == 'binary'
  --noInvNormalize      Optionally, provide this flag to fit a quantitative trait as it is, rather than after an inverse normal
                        transformation (the default for --traitType quantitative)
  --relCutoff RELCUTOFF
                        Optionally, specify the relatedness below which sparse GRM entries are set to 0; default == 0.125
  --grmMarkers GRMMARKERS
                        Optionally, specify the number of randomly selected markers used for the sparse GRM (capped at the
                        number of variants in the GRM fileset); default == 20000
  --minMAF MINMAF       Optionally, specify the minimum minor allele frequency of variants to test; default == 0.01
  --minMAC MINMAC       Optionally, specify the minimum minor allele count of variants to test; default == 20 (matching the
                        markers used to estimate the variance ratio)
  --threads THREADS     Optionally, specify the number of threads to use with PLINK2 tasks, the sparse GRM, and null model
                        fitting; default == 1
  --jobs JOBS           Optionally, specify the number of chromosomes to test in parallel; each job needs its own memory (~2.5
                        GB for ~250 samples); default == 1
  --mem MEMORY          Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                        '16000Mb' or '16000000Kb')
  --tmpDir TMPDIR       Optionally, specify the directory in which to create the temporary working directory; default is the
                        output directory
  --keepTmp             Optionally, keep the temporary working directory and its intermediate files rather than deleting them
  --plink2 PLINK2       Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
  --saigeDir SAIGEDIR   Optionally, specify a SAIGE source directory to run its extdata scripts from; default is variantopia's
                        external/SAIGE submodule, then $SAIGEDIR
  --saigeRscript SAIGERSCRIPT
                        Optionally, specify the location of an Rscript executable with the SAIGE R package installed (matching
                        the --saigeDir version); default is the pixi environment within --saigeDir, then Rscript in your system
                        PATH
  --title TITLE         Optionally, specify a title for the plot; default is the base name of the input prefix
  --rscript RSCRIPT     Optionally, specify the location of the Rscript executable used for plotting if it is not discoverable
                        in your system PATH; R packages optparse, data.table and ggplot2 are required
```

`-i` is the LD-pruned fileset, which is used both for the GRM and as the variants to test. Since pruned variants are approximately independent and most are not associated with the trait, the genomic inflation factor (λ<sub>GC</sub>, the median association statistic over its expected value) should approach 1 once confounding structure is adequately modelled. Values above 1 indicate residual confounding; values below 1 can indicate overcorrection.

`--pcSets` lists the candidate PC sets. An integer `N` means the first `N` PCs (`0` for none), and a comma-separated list means those PCs, such as `1,2,4` (or `3,` for PC3 alone).

`-o` is the directory to write the following files within:

| File | Description |
|---|---|
| `<prefix>.pc_calibration.tsv` | One row per PC set: `TAG`, `COVARIATES`, `TAU` (the GRM variance component), `LAMBDA_GC`, `N_TESTED`, `N_P_LT_1E-5` and `SUGGESTED` |
| `<prefix>.pc_calibration.png` | λ<sub>GC</sub> and tau for each PC set |
| `<prefix>.pc_calibration.plot.sh` | A shell script that re-makes the plot, such as in PDF format (see [Re-making plots as PDFs](Interpreting-outputs#re-making-plots-as-pdfs)) |
| `<prefix>.<tag>.null.log` | The SAIGE null model log of each PC set |
| `<prefix>.sparseGRM.mtx` | The sparse GRM, shared by all PC sets |

The suggested PC set is the one with λ<sub>GC</sub> closest to 1, preferring fewer PCs on ties. It is a guide rather than a rule: you may prefer the same PC set across several related analyses so they remain comparable, or fewer PCs if a PC captures the trait locus itself (see [plink pca](plink#plink-pca)). See [Interpreting SAIGE outputs](Interpreting-SAIGE-outputs#pc-calibration-saige-calibrate) for more on reading the calibration table.

## saige gwas

The `saige gwas` mode runs the association test.

```
usage: variantopia.py saige gwas [-h] [-v] -e EIGENVECFILE [--phenoColumn PHENOCOLUMN] [--traitType {binary,quantitative}]
                                 [--noInvNormalize] [--relCutoff RELCUTOFF] [--grmMarkers GRMMARKERS] [--minMAF MINMAF]
                                 [--minMAC MINMAC] [--threads THREADS] [--jobs JOBS] [--mem MEMORY] [--tmpDir TMPDIR]
                                 [--keepTmp] [--plink2 PLINK2] [--saigeDir SAIGEDIR] [--saigeRscript SAIGERSCRIPT]
                                 -i PLINKPREFIX -if {pgen,bgen,bed} -g GRMPREFIX -gf {pgen,bgen,bed} -o OUTPUTDIRECTORY
                                 (--npcs NPCS | --pcs PCS | --calibration CALIBRATIONFILE) [--covarSNPs COVARSNPS]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -e EIGENVECFILE       PLINK2 .eigenvec file of the PCA (e.g., from 'plink pca')
  -i PLINKPREFIX        Prefix of PLINK files of the variants to test (e.g., from 'plink filter'); the phenotype is taken from
                        its sample information
  -if {pgen,bgen,bed}   Specify the input PLINK file type
  -g GRMPREFIX          Prefix of LD-pruned PLINK files (e.g., from 'plink prune') used for the GRM
  -gf {pgen,bgen,bed}   Specify the GRM PLINK file type
  -o OUTPUTDIRECTORY    Location to write the null model and association results
  --npcs NPCS           Specify the number of leading PCs to use as covariates (0 for none)
  --pcs PCS             Alternatively, specify a comma-separated list of PCs to use (e.g., 1,2,4)
  --calibration CALIBRATIONFILE
                        Alternatively, specify a .pc_calibration.tsv file (from 'saige calibrate') to use its suggested PC set

optional arguments:
  --phenoColumn PHENOCOLUMN
                        Optionally, specify the sample information column holding the phenotype; default is the first phenotype
                        column (e.g., PHENO1)
  --traitType {binary,quantitative}
                        Optionally, specify the type of the phenotype: 'binary' (PLINK coding of 1 = control, 2 = case, with 0
                        or -9 as missing), tested with a logistic mixed model, or 'quantitative' (numbers, with -9 as missing),
                        tested with a linear mixed model; default == 'binary'
  --noInvNormalize      Optionally, provide this flag to fit a quantitative trait as it is, rather than after an inverse normal
                        transformation (the default for --traitType quantitative)
  --relCutoff RELCUTOFF
                        Optionally, specify the relatedness below which sparse GRM entries are set to 0; default == 0.125
  --grmMarkers GRMMARKERS
                        Optionally, specify the number of randomly selected markers used for the sparse GRM (capped at the
                        number of variants in the GRM fileset); default == 20000
  --minMAF MINMAF       Optionally, specify the minimum minor allele frequency of variants to test; default == 0.01
  --minMAC MINMAC       Optionally, specify the minimum minor allele count of variants to test; default == 20 (matching the
                        markers used to estimate the variance ratio)
  --threads THREADS     Optionally, specify the number of threads to use with PLINK2 tasks, the sparse GRM, and null model
                        fitting; default == 1
  --jobs JOBS           Optionally, specify the number of chromosomes to test in parallel; each job needs its own memory (~2.5
                        GB for ~250 samples); default == 1
  --mem MEMORY          Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                        '16000Mb' or '16000000Kb')
  --tmpDir TMPDIR       Optionally, specify the directory in which to create the temporary working directory; default is the
                        output directory
  --keepTmp             Optionally, keep the temporary working directory and its intermediate files rather than deleting them
  --plink2 PLINK2       Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
  --saigeDir SAIGEDIR   Optionally, specify a SAIGE source directory to run its extdata scripts from; default is variantopia's
                        external/SAIGE submodule, then $SAIGEDIR
  --saigeRscript SAIGERSCRIPT
                        Optionally, specify the location of an Rscript executable with the SAIGE R package installed (matching
                        the --saigeDir version); default is the pixi environment within --saigeDir, then Rscript in your system
                        PATH
  --covarSNPs COVARSNPS
                        Optionally, specify a comma-separated list of variant IDs whose ALT allele dosages are added as
                        covariates (e.g., to condition on lead variants); missing dosages are mean-imputed
```

`-i` is the fileset of variants to test, and `-g` the LD-pruned fileset used for the GRM. Filesets in `pgen` or `bgen` format are converted to `bed` (as SAIGE requires) within a temporary working directory.

The PC covariates are chosen with one of `--npcs` (the first N PCs), `--pcs` (a list of PCs) or `--calibration` (the suggested set of a `saige calibrate` table).

`--covarSNPs` adds the ALT allele dosages of variants as covariates (with missing dosages mean-imputed). This conditions the analysis on those variants: by adding a locus's lead variant, you can see which other associations are explained by it (because they are in LD with it), and which remain as independent signals. Where a strong locus has many apparently independent associations elsewhere in the genome, a conditional analysis on its lead variant is the most direct way to check whether they are real.

`-o` is the directory to write the following files within:

| File | Description |
|---|---|
| `<prefix>.pheno` | The SAIGE phenotype file: the phenotype (`y_binary`, recoded to 0/1, or `y_quantitative`), its covariates, and the IID of each sample in the model |
| `<prefix>.sparseGRM.mtx` and `.sampleIDs.txt` | The sparse GRM |
| `<prefix>.null.rda`, `.null.varianceRatio.txt` and `.null.log` | The fitted null model, its variance ratio, and its log |
| `<prefix>.saige.txt` | The association results of all tested variants |
| `<prefix>.gwas.json` | A record of the run's inputs and settings, used by `saige summarise` |

Samples are excluded from the model if their phenotype is missing, or if they are absent from the PCA; the numbers excluded are reported.

The `.gwas.json` record lists the locations of the run's inputs (relative to the output directory, so the directories can be moved together), along with their sizes. If an input is remade after the GWAS (e.g., by re-running `plink filter`), its size usually changes and `saige summarise` stops with an error, rather than summarising the results with data they were not computed from. It also records the trait type, the sample counts (cases and controls, or a summary of the quantitative trait), the variance components of the null model, the number of variants tested, the number of variants in the GRM fileset, and the variantopia and SAIGE versions.

## saige summarise

The `saige summarise` mode summarises the results of a `saige gwas` run, needing only its output directory. It takes the tested fileset, the samples in the model and the GRM fileset from the run's `.gwas.json` record, so they are always the same as those of the GWAS.

```
usage: variantopia.py saige summarise [-h] [-v] -i GWASDIR [--title TITLE] [--suggestive SUGGESTIVE] [--regionGap REGIONGAP]
                                      [--topN TOPN] [--clumpP2 CLUMPP2] [--clumpR2 CLUMPR2] [--clumpKb CLUMPKB]
                                      [--supportKb SUPPORTKB] [--linkR2 LINKR2] [--gff3 GFF3FILE] [--annotable ANNOTABLEFILE]
                                      [--chromMap CHROMMAP] [--radius RADIUS] [--annotateP ANNOTATEP]
                                      [--annotarium ANNOTARIUMDIR] [--threads THREADS] [--mem MEMORY] [--tmpDir TMPDIR]
                                      [--keepTmp] [--plink2 PLINK2] [--rscript RSCRIPT]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i GWASDIR            Output directory of a 'saige gwas' run; its recorded inputs are re-used, and results are written to its
                        'summarise' subdirectory. Re-running skips steps whose settings and variantopia version are unchanged,
                        and re-uses settings from the earlier summary that are not given again

optional arguments:
  --title TITLE         Optionally, specify a title for the plots; default is the base name of the results and their covariates
  --suggestive SUGGESTIVE
                        Optionally, specify the suggestive P threshold used for plots, associated regions and clump index
                        variants; default == 1e-5
  --regionGap REGIONGAP
                        Optionally, specify the maximum gap (bp) between suggestive variants merged into one associated region;
                        default == 2000000
  --topN TOPN           Optionally, specify the number of top variants to list; default == 50
  --clumpP2 CLUMPP2     Optionally, specify the P threshold for variants to join a clump; default == 0.01
  --clumpR2 CLUMPR2     Optionally, specify the r^2 with an index variant needed to join its clump; default == 0.2
  --clumpKb CLUMPKB     Optionally, specify the distance (kb) from an index variant within which variants can join its clump;
                        default == 2000
  --supportKb SUPPORTKB
                        Optionally, specify the distance (kb) either side of a lead variant within which tested and suggestive
                        variants are counted as its local support; default == 250
  --linkR2 LINKR2       Optionally, specify the r^2 with a stronger lead variant on another chromosome at which a lead variant
                        is flagged as linked to it; 'auto' instead flags a lead whose strongest r^2 has an empirical P < 0.05
                        (Bonferroni-adjusted for the leads compared) against the r^2 between LD-pruned variants on different
                        chromosomes; default == 'auto'
  --gff3 GFF3FILE       Optionally, specify a GFF3 of gene models to list the genes near the lead variants of regions and clumps
  --annotable ANNOTABLEFILE
                        Optionally, specify an annotable (format defined by annotarium) of best BLAST hits per transcript to
                        name the genes listed with --gff3
  --chromMap CHROMMAP   Optionally, provide a two-column TSV file relating --gff3 seqids (left) to the GWAS chromosomes (right),
                        as for 'vcf to plink --chromMap'; default is that they are the same
  --radius RADIUS       Optionally, specify the distance (bp) either side of a lead variant within which genes are listed;
                        default == 50000
  --annotateP ANNOTATEP
                        Optionally, only list genes near lead variants with P below this; default is all lead variants
  --annotarium ANNOTARIUMDIR
                        If you specify --gff3, you MUST indicate the location of the annotarium repository so variantopia can
                        import necessary code
  --threads THREADS     Optionally, specify the number of threads to use with PLINK2 clumping and lead variant inspection;
                        default == 1
  --mem MEMORY          Optionally, specify the amount of memory to use with PLINK2 clumping and lead variant inspection;
                        default == '16Gb' (equivalent to '16000Mb' or '16000000Kb')
  --tmpDir TMPDIR       Optionally, specify the directory in which to create the temporary working directory; default is the
                        output directory
  --keepTmp             Optionally, keep the temporary working directory and its intermediate files rather than deleting them
  --plink2 PLINK2       Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
  --rscript RSCRIPT     Optionally, specify the location of the Rscript executable used for plotting if it is not discoverable
                        in your system PATH; R packages optparse, data.table and ggplot2 are required
```

Results are written to the `summarise` subdirectory of the `-i` directory, so that each GWAS keeps its summary alongside it. There are four steps:

1. **plot**: Manhattan and QQ plots, a table of the top `--topN` variants, λ<sub>GC</sub> for each chromosome, and the associated regions (runs of variants with P < `--suggestive`, merged when within `--regionGap` bp). The plots show the Bonferroni threshold (0.05 divided by the number of variants tested), a less conservative threshold of 0.05 divided by the number of LD-pruned (GRM) variants (an estimate of the effective number of independent tests, M<sub>eff</sub>), and the suggestive threshold.
2. **clump**: LD clumping of associated variants into independent loci with PLINK2 `--clump`. Index variants have P < `--suggestive`, and other variants with P < `--clumpP2` within `--clumpKb` kb join an index variant's clump if their r<sup>2</sup> with it is at least `--clumpR2`. LD is computed from the samples in the null model, treating them all as founders.
3. **inspect**: an inspection of each lead variant of the regions and clumps, to help tell real associations from artefacts:
    - the direction of its effect, and the phenotypes of carriers and non-carriers of its effect allele;
    - the families its effect allele is carried in;
    - where parents are genotyped in the fileset, which parent each family's effect allele comes from, how it was inherited from earlier generations, and the number of offspring whose genotypes are impossible given their parents' (Mendelian errors). Families without genotyped parents, or a fileset without parents, are reported without these;
    - its local support: the number of tested and suggestive variants within `--supportKb` kb. A real locus is usually supported by many variants in LD with each other, while an isolated "tower" of one or two variants is suspicious;
    - whether it is in LD with a stronger lead variant on another chromosome. Variants on different chromosomes should be unlinked, so strong LD between them suggests that one is a "ghost" of the other, such as from reads of one locus mis-mapped to paralogous or rearranged sequence elsewhere in the reference genome. This is judged against the r<sup>2</sup> between 2,000 randomly selected LD-pruned variants on different chromosomes (in the samples of the null model), which describes how much LD unlinked variants share in your samples (e.g., because of family structure). If most of the LD-pruned variants were not tested (e.g., when [testing CNVs](#testing-cnvs-and-other-non-snp-markers) with a SNP GRM), the 2,000 variants are drawn from the tested variants instead. With `--linkR2 auto` (the default), a lead is flagged as linked if its strongest r<sup>2</sup> with a stronger lead is greater than expected from that distribution (an empirical P < 0.05 after Bonferroni adjustment for the number of stronger leads compared). Giving a number instead flags leads whose r<sup>2</sup> is at least that.
4. **annotate**: optionally, the genes near each lead variant, if a GFF3 of gene models is given with `--gff3`. Genes within `--radius` bp of a lead are listed, and named by an annotable (as produced by [annotarium](https://github.com/zkstewart/annotarium)) if given with `--annotable`. The GFF3's sequence IDs are related to the GWAS chromosome names by a `--chromMap` file, in the same format as [vcf to plink](vcf#vcf-to-plink) (GFF3 sequence ID on the left, GWAS chromosome on the right); it is not needed if they are the same. `--annotateP` limits the annotation to leads with P below a threshold. The [annotarium](https://github.com/zkstewart/annotarium) repository must be available, and its location given with `--annotarium`.

The output of each step is described in [Interpreting SAIGE outputs](Interpreting-SAIGE-outputs).

### Re-running a summary

Each step's settings are recorded in `<prefix>.summary.json`, alongside the variantopia version used. Re-running `saige summarise` on the same directory:

- skips steps whose settings, variantopia version and outputs are unchanged, and re-runs those that have changed (along with the steps that depend on them);
- re-uses the settings of the earlier summary for options that are not given again.

This lets a summary be extended without repeating earlier steps. For example, an annotation can be added to an earlier summary with:

```
python variantopia.py saige summarise -i saige/pc2 --gff3 genes.gff3 --annotable genes.annotation.tsv --annotarium /path/to/annotarium
```

which re-runs only the annotation step. A setting given in an earlier summary can be changed by giving it again, but not cleared; delete `<prefix>.summary.json` to start a summary afresh.

## Testing CNVs and other non-SNP markers

`saige gwas` tests the variants of `-i`, but takes the relatedness and population structure of the null model from `-g` (the GRM) and `-e` (the PCs). These don't need to be the same kind of marker. This makes it possible to test markers other than SNPs, such as copy number variant (CNV) calls, presence-absence variation, or read depth in genomic windows, against a null model built from SNPs. variantopia doesn't create these markers itself, but will test them if they are given as a VCF that PLINK2 accepts.

### Preparing the markers

Each marker is written as a biallelic pseudo-variant whose genotype stands in for an ordered class. For example, a CNV call of loss, normal or gain can be written as `0/0`, `0/1` or `1/1`, so that the tested dosage (0, 1 or 2) rises with copy number. A minimal VCF of one 1 kb window might look like:

```
##fileformat=VCFv4.2
##contig=<ID=chr1>
##ALT=<ID=CNV,Description="Copy number variable window">
##INFO=<ID=END,Number=1,Type=Integer,Description="End position of the window">
##FORMAT=<ID=GT,Number=1,Type=String,Description="Copy number class: 0/0=loss, 0/1=normal, 1/1=gain">
#CHROM  POS   ID              REF  ALT    QUAL  FILTER  INFO      FORMAT  sample1  sample2  sample3
chr1    1001  chr1:1001-2000  N    <CNV>  .     PASS    END=2000  GT      0/1      0/0      1/1
```

When preparing the markers:

- give each marker a unique ID (e.g., `chrom:start-end`), since the summary identifies variants by their ID;
- remove markers that have the same class in every sample, as they can't be tested;
- remove markers where very few samples differ from the most common class. The usual frequency filters don't work on these markers (see [Limitations](#limitations)), so this has to be done when preparing them;
- sort and index the VCF (e.g., with `bcftools sort` then `tabix`).

### Running the analysis

Convert the markers with [vcf to plink](vcf#vcf-to-plink), giving the same `.fam`, `--sampleMap` and `--chromMap` as for the SNPs, so that the sample IDs, pedigree and phenotype match the SNP filesets. Filter them with [plink filter](plink#plink-filter), but don't give `--snpsOnly`, as it would remove symbolic alleles like `<CNV>`. Then test them with the SNP GRM and PCs:

```
python variantopia.py saige gwas -i cnv.filtered -if pgen -g prefix.pruned -gf pgen -e pca/prefix.pruned.pca.eigenvec -o saige_cnv/pc2 --npcs 2
python variantopia.py saige summarise -i saige_cnv/pc2
```

Use the number of PCs chosen by `saige calibrate` for the SNPs. Don't run [plink prune](plink#plink-prune), [plink pca](plink#plink-pca), [plink king](plink#plink-king) or `saige calibrate` on the markers themselves. Neighbouring markers are often strongly correlated (e.g., adjacent windows spanning one CNV), so a few large events would dominate the GRM and PCs, and the pseudo-genotypes make kinship estimates meaningless (see below).

### Limitations

Testing markers this way is a useful screen, but the methods were designed for SNP genotypes, and several of their assumptions don't hold for pseudo-genotypes. Keep these in mind when interpreting the results:

- **The test assumes a steady trend across classes.** SAIGE fits an additive model to the dosage, so it tests whether the phenotype changes steadily from loss to normal to gain. A trait affected by only one kind of event (e.g., only losses), or by any departure from normal (e.g., both losses and gains), is detected with less power, or not at all. If this matters, encode a separate marker set for each kind of event (e.g., loss as `1/1` and not loss as `0/0`) and test each one.
- **The commonest class looks heterozygous.** In the example encoding, most samples are `0/1` at most markers. As a result:
    - allele frequencies are meaningless. A marker where nearly every sample is normal has an allele frequency near 0.5 and a high minor allele count, so `--minMAF` and `--minMAC` won't remove rare events;
    - heterozygosity, Hardy-Weinberg tests and KING kinship don't apply;
    - in the [lead variant inspection](Interpreting-SAIGE-outputs#prefixleadstsv), the allele frequency, carrier and carrier family columns describe the dosage rather than the event. The `MENDEL_ERRORS` and parental origin columns assume that the classes are inherited like diploid alleles, which they aren't (e.g., two normal parents can have offspring with a loss), so they should be ignored.
- **The M<sub>eff</sub> threshold doesn't apply.** It is 0.05 divided by the number of LD-pruned (GRM) variants, which estimates the number of independent tests among the SNPs, not among the tested markers. The Bonferroni threshold (0.05 divided by the number of markers tested) is still valid, but conservative when neighbouring markers are correlated.
- **The null model was calibrated on SNPs.** SAIGE's variance ratio is estimated from the GRM's variants. Markers whose dosages are distributed very differently (e.g., nearly all one class) may be less well calibrated, so check the QQ plot and λ<sub>GC</sub> of the results.
- **Resolution is limited by the marker.** A window-based marker is reported at its start position, but covers its whole window. A single event usually spans many correlated windows, so associations form broad peaks. When looking for candidate genes, allow for the window length and the extent of the event, not just the lead's position.
- **Calls depend on read depth.** Depth-based calls are affected by mapping quality, GC content, collapsed repeats and reads mis-mapped from paralogous sequence. These artefacts can be shared by many samples and correlated across chromosomes. The [linked leads](Interpreting-SAIGE-outputs#linked-leads) check helps to spot them; its null distribution is drawn from the tested markers when they aren't in the GRM.
- **Events are relative to the reference genome.** Losses and gains are called against the sequence the reads were mapped to, so sequence missing from the reference (e.g., an insertion carried by some samples) can't be seen.

Associations found this way are best treated as leads, to be confirmed by the SNP results (e.g., a CNV peak overlapping a SNP peak) or by validating the event directly.
