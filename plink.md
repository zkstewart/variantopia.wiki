# plink

`variantopia.py plink` mode has `5` sub commands at this time. They wrap [PLINK2](https://www.cog-genomics.org/plink/2.0/) to prepare a dataset for a genome-wide association study (GWAS), and to check its samples and pedigree, before association testing with [saige](saige) mode.

```
usage: variantopia.py plink [-h] [-v] {filter,king,pca,prune,qc} ...

positional arguments:
  {filter,king,pca,prune,qc}
    filter              Filter samples and variants of a dataset
    king                KING kinship and pedigree checks with a clustered heatmap
    pca                 PCA of a (pruned) dataset with diagnostic plots
    prune               Prune a dataset of biparental famil(y/ies)
    qc                  Generate QC statistics for a PLINK dataset

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
```

All sub commands utilise the following arguments:

`-i` will receive the prefix of a PLINK fileset (e.g., `output/prefix` for `output/prefix.pgen`, `output/prefix.pvar` and `output/prefix.psam`), as written by [vcf to plink](vcf#vcf-to-plink) or another `plink` sub command.

`-if` indicates the format of the `-i` fileset: `pgen` (PLINK2's native format; a Zstd-compressed `.pvar.zst` is detected automatically), `bgen` or `bed`.

`--threads`, `--mem` and `--plink2` control how PLINK2 is run. PLINK2 must either be discoverable in your system PATH, or its location given with `--plink2`.

Output files must not already exist; variantopia will not overwrite them.

A typical workflow for a GWAS of biparental families is:

```
python variantopia.py vcf to plink -i calls.vcf.gz -f samples.fam -o prefix.all -of pgen --chromMap chrom_map.tsv
python variantopia.py plink qc -i prefix.all -if pgen -o .
python variantopia.py plink filter -i prefix.all -if pgen -o prefix.qc -of pgen --nonfounders --requirePheno
python variantopia.py plink prune -i prefix.all -if pgen -o prefix.pruned -of pgen --nonfounders --requirePheno --densityCap 3
python variantopia.py plink pca -i prefix.pruned -if pgen -o pca --nonfounders
python variantopia.py plink king -i prefix.all -if pgen -o king --extract prefix.pruned.pvar.zst
```

followed by [saige calibrate](saige#saige-calibrate), [saige gwas](saige#saige-gwas) and [saige summarise](saige#saige-summarise).

## plink qc

The `plink qc` mode writes a per-sample quality report to help identify samples to exclude (e.g., with `plink filter --remove`) before analysis.

```
usage: variantopia.py plink qc [-h] [-v] -i PLINKPREFIX -if {pgen,bgen,bed} -o OUTPUTDIRECTORY [--threads THREADS]
                               [--mem MEMORY] [--plink2 PLINK2]

options:
  -h, --help           show this help message and exit
  -v, --version        show program's version number and exit

required arguments:
  -i PLINKPREFIX       Prefix of PLINK files
  -if {pgen,bgen,bed}  Specify the input PLINK file type
  -o OUTPUTDIRECTORY   Location to write output QC files

optional arguments:
  --threads THREADS    Optionally, specify the number of threads to use with PLINK2 tasks; default == 1
  --mem MEMORY         Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                       '16000Mb' or '16000000Kb')
  --plink2 PLINK2      Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
```

`-o` is the directory to write `<prefix>.sample_qc.tsv` within, alongside the PLINK2 `.smiss` and `.scount` reports it was derived from. The TSV has one row per sample with columns:

| Column | Description |
|---|---|
| `FID` | Family ID (or the IID if the fileset has no FIDs) |
| `IID` | Sample ID |
| `F_MISS` | Fraction of all variants with a missing genotype call |
| `HET_RATE` | Fraction of called SNPs that are heterozygous; indels are excluded since their calls are noisier |

Samples with an unusually high `F_MISS`, or a `HET_RATE` far from that of other samples (e.g., from contamination or a sample mix-up), are candidates for removal.

## plink filter

The `plink filter` mode selects the samples and variants to analyse, such as the variants to be tested in a GWAS.

```
usage: variantopia.py plink filter [-h] [-v] -i PLINKPREFIX -if {pgen,bgen,bed} -o OUTPUTPREFIX -of {pgen,bgen,bed}
                                   [--nonfounders] [--remove REMOVEFILE] [--requirePheno] [--snpsOnly] [--geno GENO] [--maf MAF]
                                   [--threads THREADS] [--mem MEMORY] [--plink2 PLINK2]

options:
  -h, --help           show this help message and exit
  -v, --version        show program's version number and exit

required arguments:
  -i PLINKPREFIX       Prefix of PLINK files
  -if {pgen,bgen,bed}  Specify the input PLINK file type
  -o OUTPUTPREFIX      Prefix to write the filtered PLINK files to
  -of {pgen,bgen,bed}  Specify the output PLINK file type

optional arguments:
  --nonfounders        Specify whether allele frequencies used for --maf filtering should be calculated with all samples being
                       treated as founders
  --remove REMOVEFILE  Optionally, provide a file listing samples to exclude (one IID per line, or FID and IID columns)
  --requirePheno       Optionally, exclude samples with a missing phenotype
  --snpsOnly           Optionally, retain only SNPs with A/C/G/T alleles
  --geno GENO          Optionally, specify the maximum variant missingness for a variant to be retained; default == 0.1
  --maf MAF            Optionally, specify the minimum minor allele frequency for a variant to be retained; default == 0.01
  --threads THREADS    Optionally, specify the number of threads to use with PLINK2 tasks; default == 1
  --mem MEMORY         Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                       '16000Mb' or '16000000Kb')
  --plink2 PLINK2      Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
```

`-o` is the prefix to write the filtered fileset to, in the `-of` format.

`--remove` and `--requirePheno` select samples: the former excludes samples listed in a file, and the latter excludes samples whose phenotype is missing.

`--geno`, `--maf` and `--snpsOnly` select variants by their missingness, minor allele frequency (MAF), and type.

`--nonfounders` affects how allele frequencies are calculated for `--maf`. By default, PLINK2 calculates them from founders only (samples without recorded parents in the fileset). In a dataset made up mostly of offspring, this can leave few samples to estimate frequencies from, so this flag treats all samples as founders.

The numbers of samples and variants retained are reported when it finishes.

## plink prune

The `plink prune` mode produces a set of high-quality, approximately independent (LD-pruned) SNPs, as used for the genetic relationship matrix (GRM) of [saige gwas](saige#saige-gwas), for PCA, and for kinship estimation.

```
usage: variantopia.py plink prune [-h] [-v] -i PLINKPREFIX -if {pgen,bgen,bed} -o OUTPUTPREFIX -of {pgen,bgen,bed}
                                  [--nonfounders] [--remove REMOVEFILE] [--requirePheno] [--geno GENO] [--maf MAF] [--r2 R2]
                                  [--windowKb WINDOWKB] [--densityCap DENSITYCAP] [--threads THREADS] [--mem MEMORY]
                                  [--tmpDir TMPDIR] [--keepTmp] [--plink2 PLINK2]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i PLINKPREFIX        Prefix of PLINK files
  -if {pgen,bgen,bed}   Specify the input PLINK file type
  -o OUTPUTPREFIX       Prefix to write the pruned PLINK files to
  -of {pgen,bgen,bed}   Specify the output PLINK file type

optional arguments:
  --nonfounders         Specify whether LD should be calculated with all samples being treated as founders; this also applies to
                        allele frequencies used for --maf filtering
  --remove REMOVEFILE   Optionally, provide a file listing samples to exclude (one IID per line, or FID and IID columns)
  --requirePheno        Optionally, exclude samples with a missing phenotype
  --geno GENO           Optionally, specify the maximum variant missingness for a SNP to be considered for pruning; default ==
                        0.05
  --maf MAF             Optionally, specify the minimum minor allele frequency for a SNP to be considered for pruning; default
                        == 0.05
  --r2 R2               Optionally, specify the r^2 threshold for both pruning stages; default == 0.2
  --windowKb WINDOWKB   Optionally, specify the window size (kb) for the second, wide-window pruning stage, or 0 to skip it;
                        default == 1000
  --densityCap DENSITYCAP
                        Optionally, cap the number of pruned SNPs in each 1 Mb bin at this multiple of the genome-wide median
                        bin count (e.g., 3); default is to not apply a density cap
  --threads THREADS     Optionally, specify the number of threads to use with PLINK2 tasks; default == 1
  --mem MEMORY          Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                        '16000Mb' or '16000000Kb')
  --tmpDir TMPDIR       Optionally, specify the directory in which to create the temporary working directory; default is the
                        output directory
  --keepTmp             Optionally, keep the temporary working directory and its intermediate files rather than deleting them
  --plink2 PLINK2       Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
```

Samples and SNPs are first selected as for `plink filter` (with stricter default `--geno` and `--maf`, and SNPs only), then pruned in two stages:

1. A local window of 50 variants (step 5) removing one of each pair with r<sup>2</sup> > `--r2`.
2. A wide window of `--windowKb` kb (step 1) applying the same threshold. Families of full siblings share long haplotypes, so LD extends much further than in an unrelated population; this second stage removes the long-range LD a local window misses. Set `--windowKb 0` to skip it.

`--nonfounders` calculates LD (and allele frequencies) with all samples treated as founders. This is recommended for families, where few samples are founders. The output fileset keeps its original pedigree information.

`--densityCap` optionally thins any 1 Mb bin holding more than that multiple of the genome-wide median number of pruned SNPs per bin, keeping evenly spaced SNPs. Dense bins (e.g., in regions of high diversity or collapsed duplications) can otherwise dominate the GRM and PCA.

The number of variants remaining after each stage is reported when it finishes.

## plink pca

The `plink pca` mode runs a PCA of a (pruned) fileset and produces diagnostic plots to help choose the principal components (PCs) to use as GWAS covariates.

```
usage: variantopia.py plink pca [-h] [-v] -i PLINKPREFIX -if {pgen,bgen,bed} -o OUTPUTDIRECTORY [--nonfounders] [--npcs NPCS]
                                [--plotPCs PLOTPCS] [--title TITLE] [--threads THREADS] [--mem MEMORY] [--plink2 PLINK2]
                                [--rscript RSCRIPT]

options:
  -h, --help           show this help message and exit
  -v, --version        show program's version number and exit

required arguments:
  -i PLINKPREFIX       Prefix of PLINK files
  -if {pgen,bgen,bed}  Specify the input PLINK file type
  -o OUTPUTDIRECTORY   Location to write PCA results and plots

optional arguments:
  --nonfounders        Specify whether allele frequencies used to standardise genotypes should be calculated with all samples
                       being treated as founders
  --npcs NPCS          Optionally, specify the number of principal components to compute; default == 20
  --plotPCs PLOTPCS    Optionally, specify the number of principal components to show in the PC pairs and loadings plots;
                       default == 8
  --title TITLE        Optionally, specify a title for the plots; default is the base name of the input prefix
  --threads THREADS    Optionally, specify the number of threads to use with PLINK2 tasks; default == 1
  --mem MEMORY         Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                       '16000Mb' or '16000000Kb')
  --plink2 PLINK2      Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
  --rscript RSCRIPT    Optionally, specify the location of the Rscript executable if it is not discoverable in your system PATH;
                       R packages optparse, data.table and ggplot2 are required
```

`-o` is the directory to write the following files within:

| File | Description |
|---|---|
| `<prefix>.pca.eigenvec` | Each sample's PC scores, as used by `saige` mode (`-e`) |
| `<prefix>.pca.eigenval` | The eigenvalue of each PC |
| `<prefix>.pca.eigenvec.var` | The SNP loadings of each PC |
| `<prefix>.pca.scree.png` | Eigenvalues, and the approximate % variance, of each PC |
| `<prefix>.pca.pcs.png` | PC pairs (1 vs 2, 3 vs 4, ...) coloured by family and shaped by phenotype |
| `<prefix>.pca.loadings.png` | The absolute SNP loading of each PC along the genome |
| `<prefix>.pca.summary.tsv` | For each PC: its eigenvalue, % variance, R<sup>2</sup> explained by family, association with the phenotype, and how concentrated its loadings are |
| `<prefix>.pca.plot.sh` | A shell script that re-makes the plots, such as in PDF format (see [Re-making plots as PDFs](Interpreting-outputs#re-making-plots-as-pdfs)) |
| `<prefix>.pca.samples.psam` | The sample information used by the plots, kept for the shell script |

A PC that is explained by family is capturing population structure, which is what GWAS covariates should adjust for. A PC whose loadings are concentrated in one genomic region is instead capturing a single locus (e.g., a large inversion, or the trait locus itself); adjusting for it can remove a true association.

See [Interpreting PLINK outputs](Interpreting-PLINK-outputs#pca-plink-pca) for how to interpret the plots, summary table and loadings.

`--nonfounders` uses all samples for the allele frequencies that standardise genotypes, as for `plink prune`.

`--npcs` is the number of PCs to compute, and `--plotPCs` the number shown in the PC pairs and loadings plots.

## plink king

The `plink king` mode estimates KING-robust kinship between all pairs of samples, and checks the parent-offspring relationships recorded in the fileset's sample information.

```
usage: variantopia.py plink king [-h] [-v] -i PLINKPREFIX -if {pgen,bgen,bed} -o OUTPUTDIRECTORY [--extract EXTRACTFILE]
                                 [--minKinship MINKINSHIP] [--title TITLE] [--threads THREADS] [--mem MEMORY] [--plink2 PLINK2]
                                 [--rscript RSCRIPT]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i PLINKPREFIX        Prefix of PLINK files
  -if {pgen,bgen,bed}   Specify the input PLINK file type
  -o OUTPUTDIRECTORY    Location to write kinship results, pedigree checks and plots

optional arguments:
  --extract EXTRACTFILE
                        Optionally, restrict kinship estimation to the variants in a .pvar, .pvar.zst or .bim file (e.g., from
                        'plink prune') or a list of variant IDs; recommended unless the input is LD pruned
  --minKinship MINKINSHIP
                        Optionally, specify the minimum kinship for a recorded parent-offspring pair to pass; default == 0.177
                        (the lower bound of the first-degree range)
  --title TITLE         Optionally, specify a title for the plot; default is the base name of the input prefix
  --threads THREADS     Optionally, specify the number of threads to use with PLINK2 tasks; default == 1
  --mem MEMORY          Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                        '16000Mb' or '16000000Kb')
  --plink2 PLINK2       Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
  --rscript RSCRIPT     Optionally, specify the location of the Rscript executable if it is not discoverable in your system
                        PATH; R packages optparse, data.table and ggplot2 are required
```

`--extract` restricts kinship estimation to a set of variants, such as those of a `plink prune` output. Kinship should be estimated from LD-pruned variants. Giving the pruned variants with `--extract`, rather than running this mode on the pruned fileset, lets samples excluded from pruning (e.g., unphenotyped parents) be included.

`-o` is the directory to write the following files within:

| File | Description |
|---|---|
| `<prefix>.king.kin0` | PLINK2's kinship table of all sample pairs |
| `<prefix>.king.pedigree_check.tsv` | One row per recorded parent-offspring pair |
| `<prefix>.king.heatmap.png` | A hierarchically clustered heatmap of kinship, with each sample's recorded parents alongside |
| `<prefix>.king.plot.sh` | A shell script that re-makes the heatmap, such as in PDF format (see [Re-making plots as PDFs](Interpreting-outputs#re-making-plots-as-pdfs)) |
| `<prefix>.king.samples.psam` | The sample information used by the pedigree check and heatmap, kept for the shell script |

A true parent-offspring pair should have a kinship of about 0.25 (the first-degree range is 0.177 to 0.354), and an IBS0 (the fraction of variants where the pair share no allele) of about 0. Pairs with a kinship below `--minKinship` are given a `FAIL` status in the pedigree check, along with the genotyped sample that is the best candidate parent (`BEST_CANDIDATE`, `BEST_KINSHIP`, `BEST_IBS0`). Genotyping errors from low-depth calls inflate IBS0 and deflate kinship, so the median kinship and IBS0 across all recorded pairs are also reported, as a baseline for what a true pair looks like in your data.

In the heatmap, offspring should cluster with their siblings, and their recorded parents should form consistent blocks alongside those clusters if the pedigree is correct.

See [Interpreting PLINK outputs](Interpreting-PLINK-outputs#king-plink-king) for the degrees of relationship, and what a failed pedigree check can mean.
