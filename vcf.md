# vcf

`variantopia.py vcf` mode has `8` sub commands at this time.

```
usage: variantopia.py vcf [-h] [-v] {copynum,panel,plot,relabel,stats,filter,haplotype,to} ...

positional arguments:
  {copynum,panel,plot,relabel,stats,filter,haplotype,to}
    copynum             Copy number analysis
    panel               Produce a panel of variants from VCF data
    plot                Plot VCF data
    relabel             Update the samples and/or chromosome names of a VCF file
    stats               Generate statistics for a VCF file
    filter              Filter VCF data
    haplotype           Haplotype analysis
    to                  Reformat VCF data

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
```

## vcf copynum
`variantopia.py vcf copynum` mode has 1 sub command at this time.

```
usage: variantopia.py vcf copynum [-h] [-v] {plot} ...

positional arguments:
  {plot}
    plot         Plot copy number inferences

options:
  -h, --help     show this help message and exit
  -v, --version  show program's version number and exit
```

All sub commands utilise the following arguments:

`-i` will receive a single VCF file containing variant predictions.

`-o` is used to indicate the location to write output. The output file must not already exist.

### vcf copynum plot

The `vcf copynum plot` mode allows you to use a VCF file to infer the number of haplotype/allele copy numbers there are across a genome. It does this by identifying variant sites that are informative for potential copy number inference for each sample e.g., where a sample is a homozygote where most others are heterozygotic and vice versa. Locations with full genomic deletion should occur as a value of `0` in the plot; a value of `1` can occur in short stretches due to data noise, whereas long stretches are likely to indicate hemizygous genomic deletion; and values of `2` indicate normal diploid allele presence.

This mode assumes diploidy and is unlikely it will give a reasonable output for polyploids. It will produce an interactive plotly presentation in HTML format for manual inspection of results. Sample labels in the legend can be clicked to turn them on or off. A double-click on a sample will turn off all samples except for the sample clicked on.

```
usage: variantopia.py vcf copynum plot [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--window WINDOWSIZE]

options:
  -h, --help           show this help message and exit
  -v, --version        show program's version number and exit

required arguments:
  -i VCFFILE           Location of VCF file to plot copy numbers for
  -o OUTPUTFILENAME    Location to write output file; must end in .html

optional arguments:
  --window WINDOWSIZE  Optionally specify a window size within which to obtain a median copy number value to smooth the data;
                       default==10000 but set this to 0 or 1 to turn off window smoothing
```

`--window` will help to smooth and simplify data. It can mitigate the effect of noise in your data. This value should either be `0` or `1` to turn it off, or some reasonable window size that approximates the size you'd haplotype deletion to occur as. 

## vcf panel

The `vcf panel` mode allows for automatic picking of variants from within a VCF to be used as part of a 'variant panel'. The resulting VCF can be used for creation of a custom NGS panel or for other purposes. The goal of this mode is to pick out variants that will give the best measurement of genetic diversity. This means high call rate, high Minor Allele Count (MAC), with variants evenly spaced across a genome and with minimal linkage between adjacent variants.

```
usage: variantopia.py vcf panel [-h] [-v] -i VCFFILE -f FASTAFILE -o OUTPUTFILENAME -n NUMVARIANTS [--threads THREADS]
                                [--vtypes {snp,mnp,indel} [{snp,mnp,indel} ...]] [--biallelic]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file containing variants to panel
  -f FASTAFILE          Location of reference genome FASTA file
  -o OUTPUTFILENAME     Location to write the subset VCF file
  -n NUMVARIANTS        Specify the number of variants to aim for in the output panel.

optional arguments:
  --threads THREADS     Optionally, specify the number of threads to use with parallelisable tasks; default == 1
  --vtypes {snp,mnp,indel} [{snp,mnp,indel} ...]
                        Optionally specify one or more types of variants to allow for the panel; by default all variant types
                        are allowed i.e., '--vtypes snp mnp indel'
  --biallelic           Optionally, specify this flag to limit variants to biallelic calls and remove multiallelic calls from
                        consideration
```

`-f` indicates the reference genome that was used to create the VCF provided through `-i`. It is used to identify the length of each contig. Note that a file can be provided to `-f` with a subset of genomic contigs, and this will result in filtering of the VCF to only consider these contigs.

`-n` indicates the *approximate* number of variants that should be part of the final panel. This function will attempt to identify this many variants with approximately even spacing throughout the genome. In practice, some genomic intervals may not have any variant presence, which means no variant will be selected for that region.

`--vtypes` can be used to indicate the number of variant types that are allowed to be selected. By default all variant types are allowed, but indels can be omitted by their exclusion e.g., `--vtypes snp mnp`; alternatively, selections can be limited to indels with `--vtypes indel`.

`--biallelic` is a flag argument. When provided on the command line, this function will **only** select variants that are biallelic. Omitting this argument means that multiallelic variants can be chosen.

`--threads` indicate the number of parallel threads to run where multiprocessing is possible. This may offer some speedup in the program's operations, as large VCF files can take a while to process.


## vcf plot
The `vcf plot` mode should receive a VCF file with optional inputs of genome FASTA and/or GFF3 annotation. It enables you to generate plots of different genomic features with various statistics. Each genome feature (i.e., gene or chromosome/contig) is presented as a horizontal bar emerging from the Y-axis, and each X-axis increment corresponds to the position along each feature as residues (`-w 1`) or windows (any `-w` greater than 1).

```
usage: variantopia.py vcf plot [-h] [-v] -i VCFFILE -o OUTPUTFILENAME -s {snpnumber,mac,maf,callrate,het} -f {genes,chromosomes}
                               -w WINDOWSIZE [--aggregate {default,median,mean,minimum,maximum,sum}]
                               [--ids IDSTOPLOT [IDSTOPLOT ...]] [--genome GENOMEFILE] [--gff3 GFF3FILE]
                               [--colour {viridis,Greys,GnBu,RdBu}] [--width WIDTH] [--height HEIGHT]
                               [--annotarium ANNOTARIUMDIR]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file to plot
  -o OUTPUTFILENAME     Location to write plot output; file extension must be one of .png, .pdf, or .svg
  -s {snpnumber,mac,maf,callrate,het}
                        Specify which statistic to plot
  -f {genes,chromosomes}
                        Specify which type of feature to plot
  -w WINDOWSIZE         Specify the window size for statistics summarisation; a size of 1 will plot the statistic for each
                        nucleotide position individually, while larger sizes will aggregate the statistic over that many
                        basepairs in length.

optional arguments:
  --aggregate {default,median,mean,minimum,maximum,sum}
                        Optionally, specify how to aggregate statistical values within each window; default is 'default' which
                        means the aggregation approach will be selected automatically based on the '-s' statistic; only relevant
                        if window size (-w) > 1
  --ids IDSTOPLOT [IDSTOPLOT ...]
                        Optionally, specify the IDs of genes or chromosomes to limit plotting to; alternatively, you may specify
                        file name(s) which list these IDs, one per line.
  --genome GENOMEFILE   Specify genome file if '-f chromosomes' is used
  --gff3 GFF3FILE       Specify GFF3 file if '-f genes' is used, or if you want gene locations to be annotated on a '-f
                        chromosomes' plot
  --colour {viridis,Greys,GnBu,RdBu}
                        Optionally, specify the colour scheme to use for the plot; default is 'viridis'; refer to
                        https://matplotlib.org/stable/users/explain/colors/colormaps.html for examples
  --width WIDTH         Optionally, specify the output plot width (default=10)
  --height HEIGHT       Optionally, specify the output plot height (default=6)
  --annotarium ANNOTARIUMDIR
                        If you specify --gff3, you MUST indicate the location of the annotarium repository so variantopia can
                        import necessary code
```

`-i` will receive a single VCF file containing variant predictions.

`-o` is used to indicate the location to write the plotted output to. The output file name must end in `.pdf` or `.svg` or `.png`, and must not already exist.

`-s` is used to specify the type of statistic to plot. Available options are:
- `snpnumber` for the number of SNPs that occur
- `mac` for the Minor Allele Count
- `maf` for the Minor Allele Frequency
- `callrate` for the proportion at each position that are uncalled
- `het` for the proportion of genotypes at each position that are heterozygous

`-f` allows you to specify whether you want to generate a plot for `genes` features or for `chromosomes` features.
- `-f genes` requires `--gff3` to be specified
- `-f chromosomes` requires `--genome` to be specified

`-w` allows you to control whether statistical values should be presented for each position in a gene or chromosome/contig (`-w 1`) or if values should be binned within windows of a length specified with `-w`. If `-w` is greater than 1:
- For `-s snpnumber` the number of variants in each window will be summed.
- For all other `-s` values, the statistical value will be averaged (mean).

`--ids` allows you to specify one or more gene or chromosome/contig IDs directly through the command-line to limit the plotting to. You may also specify one or more text files listing each ID on separate lines.
- If this is not set, all values in the genome FASTA (if `-f chromosomes`) or GFF3 (if `-f genes`) will be plotted.
- Especially when using `-f genes`, you probably want to subset the GFF3 in advance or use `--ids` so as to not plot thousands of genes in a single plot, which will almost certainly be illegible.

`--genome` is only used when `-f chromosomes` has been set. It should be the same genome which was used to generate the `-i` VCF file.

`--gff3` is mandatory when `-f genes` has been set, but it may also be supplied with `-f chromosomes` if you wish to annotate markers for each gene in the GFF3 file.
- Note that ***all*** genes in the GFF3 will be annotated if running with `-f chromosomes` so you probably want to subset this file in advance.

`--colour` is used to indicate the colour scheme of plotted values. See the URL in the help information for examples of the allowed schemes.

`--width` and `--height` control the output dimensions of the plot. You may want to experiment with different values to obtain a suitable display of the data.

## vcf relabel

The `vcf relabel` mode can be used to change the sample identifiers within the VCF header `#CHROM` line, and/or the chromosome names of the VCF's `##contig` header lines and its variants.

```
usage: variantopia.py vcf relabel [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--sampleMap SAMPLEMAP] [--chromMap CHROMMAP]
                                  [--relaxSamples] [--relaxChromosomes]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file
  -o OUTPUTFILENAME     Location to write relabel VCF output

optional arguments:
  --sampleMap SAMPLEMAP
                        Location of ID mapping file with old:new identifier pairs for SAMPLES
  --chromMap CHROMMAP   Location of ID mapping file with old:new identifier pairs for CHROMOSOMES
  --relaxSamples        Optionally provide this flag if you want to allow samples in the VCF header to have no match in the ID
                        mapping file; in practice this lets you rename just a subset of samples rather than enforcing complete
                        replacement
  --relaxChromosomes    Optionally provide this flag if you want to allow chromosomes in the VCF to have no match in the ID
                        mapping file; in practice this lets you rename just a subset of chromosomes rather than enforcing
                        complete replacement
```

`--sampleMap` and `--chromMap` are used to indicate tab-separated values (TSV) files with lines like `origName	newName` indicating exact sample or chromosome name replacements. At least one must be given. By default, *all* samples (for `--sampleMap`) or chromosomes (for `--chromMap`) must be provided in these files.

`--relaxSamples` and `--relaxChromosomes` allow you to override the requirement that *all* samples or chromosomes be listed. With these flags provided, you can input a mapping file with only some `old:new` value pairs provided, to limit renaming only to the specified samples or chromosomes. The code is implemented this way to ensure that you explicitly want a mapping file which may not exactly match your VCF to be used, to provide a safeguard against mistakes.

## vcf stats
The `vcf stats` mode allows you to produce a report in tab-separated values (TSV) format of various statistics for each chromosome/contig and for each sample.

```
usage: variantopia.py vcf stats [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--threads THREADS]

options:
  -h, --help         show this help message and exit
  -v, --version      show program's version number and exit

required arguments:
  -i VCFFILE         Location of VCF file
  -o OUTPUTFILENAME  Location to write statistics output

optional arguments:
  --threads THREADS  Optionally, specify the number of threads to use with parallelisable tasks; default == 1
```

`-i` will receive a single VCF file containing variant predictions.

`-o` is used to indicate the location to write the tabular statistics file. The output file must not already exist.

An example of the output format is as follows:

```
# genome-level statistics
+--------+--------------+------------------+---------------+----------------+---------------+----------+----------+
|        | num_variants | num_multiallelic | num_biallelic | num_insertions | num_deletions | num_snps | num_mnps |
+--------+--------------+------------------+---------------+----------------+---------------+----------+----------+
|  chr1  |     1294     |       192        |     1102      |       45       |      12       |   1200   |    94    |
+--------+--------------+------------------+---------------+----------------+---------------+----------+----------+
|  chr2  |     984      |       87         |     897       |       67       |      32       |   725    |   258    |
+--------+--------------+------------------+---------------+----------------+---------------+----------+----------+
|  Total |     2278     |       279        |     1999      |      112       |      44       |   1925   |   333    |
+--------+--------------+------------------+---------------+----------------+---------------+----------+----------+
##
# sample-level statistics
+---------+----------------------------------------------------------------------------------------------------------+------------+
|         | num_called | num_uncalled | num_hom | num_het | DP_median | DP_mean | AD_median | AD_mean | DP-AD_median | DP-AD_mean |
+---------+----------------------------------------------------------------------------------------------------------+------------+
| sample1 |    1694    |      488     |  1166   |   528   |     4     |  36.412 |     4     |  46.312 |     0.512    |     0      |
+---------+-----------------------------------------------------------------------------------------------------------------------+
| sample2 |    1790    |      392     |  1536   |   254   |     3     |  27.926 |     3     |  29.988 |     0.210    |     0      |
+---------+-----------------------------------------------------------------------------------------------------------------------+
```

For the genome-level statisics:
- The first `num_variants` column indicates the total number of variant positions in the VCF file.
- The second `num_multiallelic` column indicates the number of variants that are multiallelic (i.e., multiple REF values exist).
- The third `num_biallelic` column indicates the number of variants that are biallelic (i.e., only one REF value exists).
- The fourth `num_insertions` column indicates the number of variants that involve an insertion relative to the reference genome.
- The fifth `num_deletions` column indicates the number of variants that involve a deletion relative to the reference genome.
-- Note that, when multiallelic variants are present, a single variant position can be both an insertion and a deletion.
- The sixth `num_snps` column indicates the number of variants that involve a single-nucleotide polymorphism (SNP).
- The seventh `num_mnps` column indicates the number of variants that involve a multi-nucleotide polymorphism (MNP).

For the sample-level statistics:
- The first `num_called` column indicates the number of variant positions which were genotyped in this sample.
- The second `num_uncalled` column indicates the number of variant positions which were ***not*** genotyped in this sample.
- The third `num_hom` column indicate the number of called genotypes which are homozygous.
- The fourth `num_het` column indicates the number of called genotypes which are heterozygous.
- The fifth `DP_median` column indicates the median depth (`DP`) for variant calls in this sample.
- The sixth `DP_mean` column indicates the mean depth (`DP`) for variant calls in this sample.
- The seventh `AD_median` column indicates the median allele depth (`AD`) for variant calls in this sample.
- The eight `AD_mean` column indicates the mean allele depth (`AD`) for variant calls in this sample.
- The ninth `DP-AD_median` column indicates the median difference between the `DP` and `AD` values in this sample.
- The tenth `DP-AD_mean` column indicates the the mean difference between the `DP` and `AD` values in this sample.
-- The difference between `DP` and `AD` may hint at possibly undetected increased ploidy level in your sample.
-- Specifically, a polyploid sample called as a diploid may have three alleles (e.g., `A/T/G`) but will be called as a diploid (e.g., `A/T`) meaning the reads that align to the `G` allele will appear in the `DP` but not in the `AD` value.

Note that FORMAT fields which do not exist in your VCF (e.g., `AD` and/or `DP`) will have values of `.` indicated instead of numbers.

## vcf filter
The `vcf filter` mode filters a VCF down to the variants which overlap features in a GFF3 file, such as those within genes. The filtered VCF is written to `-o`, and is bgzip compressed if its name ends with `.gz`.

```
usage: variantopia.py vcf filter [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--gff3 GFF3FILE] [--feature FEATURETYPE]
                                 [--annotarium ANNOTARIUMDIR]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file
  -o OUTPUTFILENAME     Location to write filtered VCF output

optional arguments:
  --gff3 GFF3FILE       Optionally specify the location of a GFF3 file to filter variants down to those which overlap with the
                        indicated --feature type
  --feature FEATURETYPE
                        If you specify --gff3, you may optionally indicate which feature type in the GFF3 should be used for
                        overlap filtration (default='gene')
  --annotarium ANNOTARIUMDIR
                        If you specify --gff3, you MUST indicate the location of the annotarium repository so variantopia can
                        import necessary code
```

`--gff3` gives the GFF3 file of features, and `--feature` the type of feature (the GFF3's third column) to filter to; by default, `gene`. A variant is kept if its position falls within any feature of that type. Reading the GFF3 uses code from the [annotarium](https://github.com/zkstewart/annotarium) repository, whose location must be given with `--annotarium`. Without `--gff3`, all variants are kept.

## vcf haplotype
`vcf haplotype` is still to be implemented.

```
usage: variantopia.py vcf haplotype [-h] [-v]

options:
  -h, --help     show this help message and exit
  -v, --version  show program's version number and exit
```

## vcf to

The `vcf to` mode has no immediate functions. It syntactically bridges the `vcf` mode to one of several output file types that you can convert a VCF in***to***.

```
usage: variantopia.py vcf to [-h] [-v] {cf,geno,msa,plink,pos,table} ...

positional arguments:
  {cf,geno,msa,plink,pos,table}
    cf                  Convert to CF format e.g., for IQ-TREE2
    geno                Convert to geno format e.g., for ngsLD
    msa                 Convert to MSA format of just variants e.g., for tree building
    plink               Convert to PLINK2 format for subsequent analyses
    pos                 Convert to pos format e.g., for tree ngsLD
    table               Convert to table format e.g., for manual inspection

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
```

All sub commands utilise the following arguments:

`-i` will receive a single VCF file containing variant predictions.

`-o` is used to indicate the location to write output. The output file must not already exist.

### vcf to cf

The `vcf to cf` mode is used to generate a counts frequency (`cf`) file format as used by IQ-TREE2 for PoMo tree building.

```
usage: variantopia.py vcf to cf [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--genomeFile GENOMEFILE] [--snps]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file to reformat
  -o OUTPUTFILENAME     Location to write reformatted file

optional arguments:
  --genomeFile GENOMEFILE
                        Specify genome file unless --snps is used
  --snps                Optionally, produce a .cf with only SNPs present
```

`--genomeFile` is used to indicate a genome FASTA file to allow for all positions to be encoded in `cf` format; unless you specify `--snps` which will produce a `cf` file with only SNP variants shown.

### vcf to geno

The `vcf to geno` mode is used to generate a `geno` file format as used by [ngsLD](https://github.com/fgvieira/ngsLD) for linkage disequilibrium calculations.

```
usage: variantopia.py vcf to geno [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--uncalled UNCALLEDCHARACTER] [--keepM] [--keepI]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file to reformat
  -o OUTPUTFILENAME     Location to write reformatted file

optional arguments:
  --uncalled UNCALLEDCHARACTER
                        Optionally, set the character to use for uncalled genotypes. Default is -1.
  --keepM               Optionally, keep multiallelic sites in the output file
  --keepI               Optionally, keep indels in the output file
```

`--uncalled` is used to set the string used for representing uncalled genotypes; by default these will be shown as `-1` as suggested by the software.

`--keepM` and `--keepI` will prevent the default filtration of multiallelic and indel variants; ngsLD expects these to be filtered, so you should omit these arguments unless using the format for something other than ngsLD.

### vcf to plink

The `vcf to plink` mode converts a VCF into a [PLINK2](https://www.cog-genomics.org/plink/2.0/) fileset, as the starting point of a GWAS with the [plink](plink) and [saige](saige) modes. PLINK2 must be installed (see [Installing variantopia](Installing-variantopia)).

```
usage: variantopia.py vcf to plink [-h] [-v] -i VCFFILE -f FAMFILE -o OUTPUTPREFIX -of {pgen,bgen,bed} [--chromMap CHROMMAP]
                                   [--sampleMap SAMPLEMAP] [--threads THREADS] [--mem MEMORY] [--maxAlleles MAXALLELES]
                                   [--allowMissing] [--tmpDir TMPDIR] [--keepTmp] [--plink2 PLINK2]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file to reformat
  -f FAMFILE            Location of .fam file describing each sample's family, parents, sex and phenotype, matched to VCF
                        samples by IID
  -o OUTPUTPREFIX       Prefix to write the PLINK fileset to
  -of {pgen,bgen,bed}   Specify the output PLINK file type

optional arguments:
  --chromMap CHROMMAP   Optionally, provide a two-column TSV file relating VCF contigs (left) to simple PLINK-compliant
                        chromosome numbers (right). Unlisted contigs are removed from the resulting outputs
  --sampleMap SAMPLEMAP
                        Optionally, provide a two-column TSV file relating VCF samples (left) to their sample IID listed in the
                        .fam file (right). Unlisted samples are removed from the resulting outputs
  --threads THREADS     Optionally, specify the number of threads to use with PLINK2 tasks; default == 1
  --mem MEMORY          Optionally, specify the amount of memory to use with PLINK2 tasks; default == '16Gb' (equivalent to
                        '16000Mb' or '16000000Kb')
  --maxAlleles MAXALLELES
                        Optionally, specify the maximum number of alleles (REF + ALTs) for a variant to be retained, or 0 for no
                        limit; default == 2 (biallelic variants only)
  --allowMissing        Optionally, keep samples absent from the .fam file as unphenotyped samples rather than raising an error
  --tmpDir TMPDIR       Optionally, specify the directory in which to create the temporary working directory; default is the
                        output directory
  --keepTmp             Optionally, keep the temporary working directory and its intermediate files rather than deleting them
  --plink2 PLINK2       Optionally, specify the location of the plink2 executable if it is not discoverable in your system PATH
```

Unlike the other `vcf to` sub commands, `-o` is the *prefix* of the fileset to write (e.g., `output/prefix` writes `output/prefix.pgen`, `output/prefix.pvar.zst` and `output/prefix.psam` for `-of pgen`).

`-f` is a [.fam file](https://www.cog-genomics.org/plink/2.0/formats#fam) describing each sample's family ID, IID, father, mother, sex and phenotype. Samples are matched to the VCF by their IID, rather than by their order in the file (which is how PLINK2 would otherwise assign them), so the .fam file can list its samples in any order. A VCF sample absent from the .fam file causes an error, unless `--allowMissing` is given to keep it as an unphenotyped sample.

`--chromMap` relates VCF contig names to simple chromosome names that PLINK2 accepts (e.g., `NC_068562.1	1`); contigs that are not listed (e.g., unplaced scaffolds) are removed. `--sampleMap` similarly relates VCF sample names to the IIDs of the .fam file, removing samples that are not listed.

Variant IDs are set to `CHR:POS:REF:ALT`, so that every variant has a unique ID, and variants are sorted by position. `--maxAlleles` limits the number of alleles of retained variants, keeping only biallelic variants by default.

### vcf to pos

The `vcf to pos` mode is used to generate a `pos` file counterpart to the `geno` format used by [ngsLD](https://github.com/fgvieira/ngsLD) for linkage disequilibrium calculations.

```
usage: variantopia.py vcf to pos [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--header] [--keepM] [--keepI]

options:
  -h, --help         show this help message and exit
  -v, --version      show program's version number and exit

required arguments:
  -i VCFFILE         Location of VCF file to reformat
  -o OUTPUTFILENAME  Location to write reformatted file

optional arguments:
  --header           Optionally, add a header to the output file
  --keepM            Optionally, keep multiallelic sites in the output file
  --keepI            Optionally, keep indels in the output file
```

`--header` is used to specify whether you want the output file to have a header. With ngsLD this would necessitate you input the file with `--posH` rather than `--pos`.

`--keepM` and `--keepI` behave the same as seen with [vcf to geno](https://github.com/zkstewart/variantopia/wiki/vcf#vcf-to-geno) You should produce both `pos` and `geno` files with the same flags to have compatible files for ngsLD input.

### vcf to table

The `vcf to table` mode is used to generate a human-readable format from a VCF file.

```
usage: variantopia.py vcf to table [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--sampleOrder SAMPLEORDERFILE]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file to reformat
  -o OUTPUTFILENAME     Location to write reformatted file

optional arguments:
  --sampleOrder SAMPLEORDERFILE
                        Optionally, specify a text file listing the order of samples (as columns) in the output table; default
                        is to use the VCF header order
```

`--sampleOrder` allows you to reorder the output according to the samples listed in a provided headerless, one-value-per-line file.

The output format is exampled by:

```
+--------+-----+-----+-----+---------+---------+---------+-----+
| #CHROM | POS | REF | ALT | Sample1 | Sample2 | Sample3 | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
|  chr1  | 468 |  A  |  G  |   A/A   |   A|G   |   G/G   | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
|  chr1  | 982 |  T  | G,C |   T/G   |   T|C   |   C/C   | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
|  chr2  |  12 |  TG | TGG |  TG/TG  | TG|TGG  |  TG/TG  | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
```

Or in other words, you can expect each variant (row) to have the following columns:
- #CHROM
    - The chromosome/contig identifier the variant was predicted on
- POS
    - The position (in bp) of the variant.
- REF
    - The reference genome sequence.
- ALT
    - The variant sequence(s) with comma separation if multiallelic.
- sample_genotype
    - One column for each sample, where the genotype is shown with the alleles and a `/` separator for unphased and `|` separator for phased genotypes.

### vcf to msa

The `vcf to msa` mode is used to generate a multiple sequence alignment (MSA) of just the variants encoded by a VCF. In other words, each nucleotide in the MSA corresponds to a variant position. This is not amenable to true phylogenetic methods which assume a real biological sequence. Instead it may be used with similarity matrices and parsimony based analysis.

```
usage: variantopia.py vcf to msa [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--ploidy PLOIDY]

options:
  -h, --help         show this help message and exit
  -v, --version      show program's version number and exit

required arguments:
  -i VCFFILE         Location of VCF file to reformat
  -o OUTPUTFILENAME  Location to write reformatted file

optional arguments:
  --ploidy PLOIDY    Optionally, indicate the ploidy of the samples (default: 2)
```

`--ploidy` allows you to specify whether your genotypes have been called as diploids (`--ploidy 2`; default value if not provided) or some other ploidy level. It is used to impute gaps for samples that have an uncalled genotype at any position. In cases where no data is missing, this has no effect.
