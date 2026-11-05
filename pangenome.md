# pangenome

`variantopia.py pangenome` mode has `2` sub commands at this time. They analyse a biparental cross using a pangenome of the two parents, with progeny genotyped against it, to infer which parental haplotypes each progeny inherited.

```
usage: variantopia.py pangenome [-h] [-v] {paint,plot} ...

positional arguments:
  {paint,plot}
    paint        Infer parental haplotype blocks inherited by progeny
    plot         Plot pangenome haplotypes

options:
  -h, --help     show this help message and exit
  -v, --version  show program's version number and exit
```

All sub commands utilise the following arguments:

`-i` will receive a single VCF file containing both parents and their progeny, as described below. It should be bgzipped and indexed.

`-o` is used to indicate the location to write output. Output files must not already exist; variantopia will not overwrite them.

## The expected VCF

`pangenome` mode expects a VCF combining two sources of genotypes:

- **The parents, from the pangenome.** A pangenome built with [cactus-pangenome](https://github.com/ComparativeGenomicsToolkit/cactus) (Minigraph-Cactus) from haplotype-resolved assemblies of both parents, with one parental haplotype chosen as the reference. Its VCF (e.g., from `--vcf --vcfwave`) gives the reference parent as a haploid column holding its *other* haplotype, since the reference haplotype is implicit in the REF alleles. The second parent is a diploid column whose genotypes are phased (`0|1`), with each allele position consistently representing one of its assembled haplotypes.
- **The progeny, from short reads.** Short reads of each progeny mapped to the pangenome with [vg giraffe](https://github.com/vgteam/vg), surjected onto the reference paths, and genotyped (e.g., with `bcftools mpileup` and `bcftools call`). These genotypes are unphased.

The two are merged into one VCF at their shared sites (e.g., with `bcftools isec` and `bcftools merge`) so that each site holds the parents' haplotypes and the progeny genotypes together. Any sample that is not one of the two parents is treated as a progeny.

Since the parental genotypes are phased, the alleles carried by each of the four parental haplotypes are known at every site. This is what allows the inherited haplotypes of each progeny to be traced, even though the progeny genotypes themselves are unphased.

A typical workflow is:

```
python variantopia.py pangenome paint -i cross.vcf.gz -p ParentA ParentB -r ParentB -o cross.paint.tsv
python variantopia.py pangenome plot paint -i cross.vcf.gz -t cross.paint.tsv -o cross.paint.png
```

## pangenome paint

The `pangenome paint` mode infers, for each progeny, which haplotype of each parent it inherited along every chromosome. This is a form of *in silico* chromosome painting: each progeny carries one recombined haplotype from each parent, and this mode reports the stretches (blocks) of those haplotypes that derive from each of the parent's two haplotypes. The boundaries between blocks are the crossovers that occurred during meiosis.

```
usage: variantopia.py pangenome paint [-h] [-v] -i VCFFILE -p PARENTS PARENTS -r REFERENCE -o OUTPUTFILENAME
                                      [--refHap REFERENCEHAPLOTYPE] [--rate RECOMBINATIONRATE] [--error ERRORRATE]
                                      [--minGQ MINGQ] [--maxSiteError MAXSITEERROR] [--minBlock MINBLOCKSIZE]
                                      [--minMarkers MINMARKERS] [--phaseShared PHASESHARED]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of VCF file containing pangenome parent haplotypes and progeny genotypes
  -p PARENTS PARENTS    Specify the two parent samples
  -r REFERENCE          Specify the parent sample that provided the pangenome reference; see --refHap for which of its
                        haplotypes this was
  -o OUTPUTFILENAME     Location to write output TSV file of haplotype blocks; phase switch corrections are written alongside it
                        to <prefix>.phase_segments.tsv

optional arguments:
  --refHap REFERENCEHAPLOTYPE
                        Optionally specify which haplotype of the -r parent was the pangenome reference; its other haplotypes
                        are assumed to occur in the VCF in sequential order; default == 1
  --rate RECOMBINATIONRATE
                        Optionally specify the expected recombination rate in cM/Mb; default == 1.0
  --error ERRORRATE     Optionally specify the expected rate of progeny genotyping errors; default == 0.02
  --minGQ MINGQ         Optionally specify the minimum GQ for a progeny genotype to be used; default == 30
  --maxSiteError MAXSITEERROR
                        Optionally specify the maximum proportion of progeny at a site whose genotypes cannot be inherited from
                        the parents before the site is ignored; default == 0.2
  --minBlock MINBLOCKSIZE
                        Optionally specify the minimum size (bp) of a haplotype block flanked by crossovers on both sides, i.e.,
                        the minimum realistic distance between two crossovers; shorter blocks are merged into their neighbours;
                        default == 1000000
  --minMarkers MINMARKERS
                        Optionally specify the minimum net number of markers (supporting minus conflicting) for a haplotype
                        block; blocks with fewer are merged into their neighbours; default == 50
  --phaseShared PHASESHARED
                        Optionally specify the minimum proportion of offspring (and at least 3) sharing a breakpoint for it to
                        be treated as a phase switch error in the parent's haplotypes and corrected; set to 0 to disable;
                        default == 0.75
```

`-p` names the two parent samples, which must be different samples. Their order determines the order of parents in the output and plots.

`-r` names the parent that provided the pangenome reference; it must be one of the `-p` samples. By default, its haplotype `1` is the reference haplotype, and its haplotype `2` is the haplotype in its VCF column. The other parent's haplotypes `1` and `2` are the first and second alleles of its phased genotypes. Phase switch correction can swap these labels on parts of a chromosome; these are recorded as described [below](#phase-segments-format).

`--refHap` indicates which haplotype of the `-r` parent was used as the pangenome reference, if it was not its first. For example, `--refHap 2` makes haplotype `2` the reference haplotype, and haplotype `1` the haplotype in its VCF column. This only changes which label each haplotype receives; the crossovers are the same either way. The parent's other haplotypes are assumed to be in sequential order in the VCF.

Both parents must be diploid once the reference haplotype is included, so `pangenome paint` stops with an error if a parent has any other number of haplotypes. This also catches the wrong sample being given to `-r`.

`-o` is the location to write the TSV of haplotype blocks, described [below](#output-format). Unless `--phaseShared 0` is given, a second file is written alongside it, named by replacing any `.tsv` suffix of `-o` with `.phase_segments.tsv`, as described [below](#phase-segments-format). Neither file may already exist.

### How it works

1. **Site selection.** Sites are kept where both parents are genotyped and at least one is heterozygous; at other sites, every progeny genotype is equally consistent with each parental haplotype.
2. **Genotype filtering.** Progeny genotypes with a GQ below `--minGQ` are treated as missing. Sites are then dropped if more than a `--maxSiteError` proportion of progeny have genotypes that could not have been inherited from the parents, since these sites are likely to be systematically miscalled.
3. **Haplotype inference.** A hidden Markov model infers the most likely sequence of inherited haplotypes for each progeny. Its four states are the combinations of which haplotype was inherited from each parent. Switching between states (a crossover) becomes more likely with the physical distance between sites, according to `--rate`, while `--error` allows for progeny genotypes that disagree with the inherited haplotypes.
4. **Smoothing.** Blocks are formed from the inferred haplotypes, and implausible blocks are merged into their neighbours. A block flanked by crossovers on both sides and shorter than `--minBlock` would require two crossovers implausibly close together. A block with a net support (supporting minus conflicting markers) below `--minMarkers` is too weakly evidenced to be trusted. Blocks at the ends of a chromosome need only meet `--minMarkers`, since they imply a single crossover.
5. **Phase switch correction.** A breakpoint shared by at least a `--phaseShared` proportion of the progeny (and at least 3 progeny) at the same location is treated as a phase switch error in that parent's assembled haplotypes, not a crossover. That parent's haplotype labels are swapped between these locations so that each label follows one haplotype along the whole chromosome, and the blocks are derived again. This allows for two possible labellings, which differ only by which haplotype is called `1` or `2`; the one that agrees with the assembly over the most base pairs is used. See [Phase switch corrections](Interpreting-pangenome-outputs#phase-switch-corrections) for details.

`--rate` should approximate the expected recombination rate of your organism. Lower values favour longer blocks and fewer crossovers.

`--error` should approximate the rate of genotyping errors in the progeny. Short read genotypes at low depth are prone to errors (e.g., heterozygotes called as homozygotes), and `--minGQ` removes the least reliable of them.

`--minBlock` is the shortest distance you consider realistic between two crossovers on the same chromosome. Crossover interference makes close double crossovers rare in most organisms. In practice, the shorter blocks removed by this setting are usually artefacts at a single locus, such as a misassembled or collapsed region, rather than true double crossovers.

`--phaseShared` can be set to `0` to disable phase switch correction, such as if you believe the parental haplotypes are correctly phased, or have too few progeny for shared breakpoints to be meaningful.

For each chromosome, the number of sites retained is reported, as are any phase switches that were corrected:

```
# reference#0#chr2: retained 37359 of 37535 informative sites
# reference#0#chr2: corrected ParentA phase switch at ~12500866 (shared by 6 of 6 offspring)
```

### Output format

`pangenome paint` produces a TSV file with one row per haplotype block, and format like:

```
+----------+------------------+----------+----------+---------+-----------+------------+-------------+
|  sample  |      chrom       |  start   |   end    | parent  | haplotype | supporting | conflicting |
+----------+------------------+----------+----------+---------+-----------+------------+-------------+
| Progeny3 | reference#0#chr1 |  3003144 | 28799002 | ParentA |     1     |    14962   |     135     |
+----------+------------------+----------+----------+---------+-----------+------------+-------------+
| Progeny3 | reference#0#chr1 | 28800056 | 29997407 | ParentA |     2     |      714   |       4     |
+----------+------------------+----------+----------+---------+-----------+------------+-------------+
| Progeny3 | reference#0#chr1 |  3000479 |  5999097 | ParentB |     2     |     1697   |      12     |
+----------+------------------+----------+----------+---------+-----------+------------+-------------+
| Progeny3 | reference#0#chr1 |  6000161 | 21999429 | ParentB |     1     |     9249   |      78     |
+----------+------------------+----------+----------+---------+-----------+------------+-------------+
| Progeny3 | reference#0#chr1 | 22001286 | 29997407 | ParentB |     2     |     4640   |      36     |
+----------+------------------+----------+----------+---------+-----------+------------+-------------+
```

| Column | Description |
|---|---|
| `sample` | The progeny sample |
| `chrom` | The chromosome, as named in the VCF |
| `start`, `end` | The positions (1-based, inclusive) of the block's first and last supporting markers |
| `parent` | The parent this block was inherited from; each progeny has one haplotype from each parent |
| `haplotype` | Which of that parent's haplotypes (`1` or `2`) the block derives from |
| `supporting` | The number of markers whose progeny genotype fits this haplotype but not the parent's other haplotype |
| `conflicting` | The number of markers whose progeny genotype fits the parent's other haplotype instead |

In this example, `Progeny3` inherited a haplotype from `ParentA` that switches from its haplotype `1` to its haplotype `2` at ~28.8 Mb of chr1, and a haplotype from `ParentB` that switches from its haplotype `2` to `1` at ~6 Mb, then back to `2` at ~22 Mb. These examples come from the hypothetical cross described on the [Interpreting pangenome outputs](Interpreting-pangenome-outputs) page.

Markers whose genotype fits both of a parent's haplotypes (e.g., a heterozygous progeny when both parents are heterozygous for the same alleles) are not counted in either column. The gap between two consecutive blocks is the interval within which the crossover occurred. Interpreting these values is described on the [Interpreting pangenome outputs](Interpreting-pangenome-outputs) page.

### Phase segments format

`pangenome paint` also records the segments of each chromosome that were separated by a phase switch, for each parent where a correction was made, in `<prefix>.phase_segments.tsv` with format like:

```
+------------------+---------+----------+----------+----------+--------+
|      chrom       | parent  |  start   |   end    |  labels  | shared |
+------------------+---------+----------+----------+----------+--------+
| reference#0#chr2 | ParentA |      591 | 12500866 | assembly |   .    |
+------------------+---------+----------+----------+----------+--------+
| reference#0#chr2 | ParentA | 12500867 | 24999588 | swapped  |   6    |
+------------------+---------+----------+----------+----------+--------+
```

| Column | Description |
|---|---|
| `chrom` | The chromosome, as named in the VCF |
| `parent` | The parent whose haplotypes were corrected |
| `start`, `end` | The positions (1-based, inclusive) of the segment; the first segment begins at the chromosome's first retained site and the last ends at its last retained site |
| `labels` | `assembly` if a haplotype's label in this segment is its label in the VCF, or `swapped` if haplotypes `1` and `2` are exchanged relative to the VCF |
| `shared` | The number of progeny sharing the phase switch at the start of this segment, or `.` for the first segment |

A chromosome and parent that are absent from this file had no corrections, so their labels match the VCF throughout. The file contains only its header line if no corrections were made.

## pangenome plot
The `pangenome plot` mode has `3` sub commands.

```
usage: variantopia.py pangenome plot [-h] [-v] {paint,heterozygosity,inheritance} ...

positional arguments:
  {paint,heterozygosity,inheritance}
    paint               Circos plot of progeny painted with inherited parental haplotypes
    heterozygosity      Progeny homozygosity and heterozygosity along chromosomes
    inheritance         Inferences of progeny haplotype inheritance

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
```

### pangenome plot paint

The `pangenome plot paint` mode draws the haplotype blocks of [pangenome paint](#pangenome-paint) as a circos plot using [pyCirclize](https://github.com/moshi4/pyCirclize).

```
usage: variantopia.py pangenome plot paint [-h] [-v] -i VCFFILE -t PAINTFILE -o OUTPUTFILENAME [--samples SAMPLES [SAMPLES ...]]
                                           [--colours COLOURS COLOURS COLOURS COLOURS] [--ticks TICKINTERVAL] [--size FIGSIZE]
                                           [--labelSize LABELSIZE]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of the VCF file given to 'pangenome paint' mode; its header provides chromosome lengths
  -t PAINTFILE          Location of the TSV file produced by 'pangenome paint' mode
  -o OUTPUTFILENAME     Location to write output file; must end in .pdf, .png, or .svg

optional arguments:
  --samples SAMPLES [SAMPLES ...]
                        Optionally specify one or more progeny samples to plot, from outermost to innermost; default is all
                        samples in file order
  --colours COLOURS COLOURS COLOURS COLOURS
                        Optionally specify four colours for the first parent's haplotypes 1 and 2, then the second parent's
                        haplotypes 1 and 2; default is '#1f5fa8 #8ec1ee #c75a00 #fdbf80'
  --ticks TICKINTERVAL  Optionally specify the interval (bp) between labelled chromosome ticks; default == 10000000
  --size FIGSIZE        Optionally specify the width and height (inches) of the figure; default == 10
  --labelSize LABELSIZE
                        Optionally specify the font size of sample labels; default is scaled to the track height, up to a
                        maximum of 8
```

`-i` is only read for the chromosome lengths in its header, since the TSV given to `-t` does not record them. Only chromosomes with painted blocks are plotted, in the order they occur in the VCF header.

`-t` is the TSV file written by [pangenome paint](#pangenome-paint).

`-o` is used to indicate the location to write the plot to. The output file name must end in `.pdf` or `.svg` or `.png`, and must not already exist.

`--samples` selects which progeny to plot and the order to plot them in, from the outermost to the innermost rings. Plotting fewer samples gives each more space.

`--colours` replaces the default colours, which are dark and light blue for the first parent's haplotypes `1` and `2`, and dark and light orange for the second parent's. Any colour recognised by matplotlib can be given, such as `red` or `#ff0000`.

`--ticks` sets the interval between labelled ticks around each chromosome, with unlabelled minor ticks at a tenth of this interval.

`--labelSize` sets the font size of the sample labels. By default it is scaled to the height of each sample's rings and is kept small, so that long sample names fit within the space available for them; you may wish to increase it when sample names are short.

The plot is laid out as:

- **Chromosomes** as sectors around the circle, labelled without any [PanSN](https://github.com/pangenome/PanSN-spec) prefix (e.g., `reference#0#chr1` is labelled `chr1`), with ticks giving positions in Mb.
- **Each progeny as a pair of rings**, with its outer ring showing the haplotype inherited from the first parent, and its inner ring the haplotype inherited from the second parent. A wider gap separates the pairs of each progeny.
- **Sample labels** within an opening at the top of the circle, aligned with each pair of rings.
- **A legend** at the centre of the circle, giving the colour of each parental haplotype.

Regions without painted blocks are shown in grey. An example plot, and how to read it, is given on the [Interpreting pangenome outputs](Interpreting-pangenome-outputs#circos-plot-pangenome-plot-paint) page.

### pangenome plot heterozygosity

The `pangenome plot heterozygosity` mode plots whether each progeny is homozygous or heterozygous along its chromosomes. It considers sites where the parents could pass on a heterozygous genotype, and plots a value of `1` (homozygous) or `2` (heterozygous) for each progeny genotype consistent with the parents, smoothed with a weighted moving average of 5 variants.

```
usage: variantopia.py pangenome plot heterozygosity [-h] [-v] -i VCFFILE -p PARENTS PARENTS -r REFERENCE -o OUTPUTFILENAME

options:
  -h, --help          show this help message and exit
  -v, --version       show program's version number and exit

required arguments:
  -i VCFFILE          Location of pangenome VCF file
  -p PARENTS PARENTS  Specify the two parent samples; can be duplicate for selfing
  -r REFERENCE        Specify the reference sample
  -o OUTPUTFILENAME   Location to write output file
```

`-p` and `-r` are as described for [pangenome paint](#pangenome-paint), except that the same sample can be given twice to `-p` for a selfed population.

`-o` is the location to write the plot to, which has one row per progeny and one column per chromosome. Its format is chosen by the file extension (e.g., `.png` or `.pdf`).

### pangenome plot inheritance

The `pangenome plot inheritance` mode plots the likelihood that each progeny inherited each of the four parental haplotypes along its chromosomes. At each site, the alleles of each progeny genotype are assigned to the parental haplotypes that could have provided them, with alleles that could have come from more than one haplotype being shared between them. These values are smoothed with a weighted moving average of 5 variants and plotted as one line per parental haplotype.

```
usage: variantopia.py pangenome plot inheritance [-h] [-v] -i VCFFILE -p PARENTS PARENTS -r REFERENCE -o OUTPUTFILENAME
                                                 [--refHap REFERENCEHAPLOTYPE]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i VCFFILE            Location of pangenome VCF file
  -p PARENTS PARENTS    Specify the two parent samples; can be duplicate for selfing
  -r REFERENCE          Specify the reference sample
  -o OUTPUTFILENAME     Location to write output file

optional arguments:
  --refHap REFERENCEHAPLOTYPE
                        Optionally specify which haplotype of the -r parent was the pangenome reference; its other haplotypes
                        are assumed to occur in the VCF in sequential order; default == 1
```

`-p`, `-r` and `-o` are as described for [pangenome plot heterozygosity](#pangenome-plot-heterozygosity).

`--refHap` is as described for [pangenome paint](#pangenome-paint), and determines which plotted line is labelled as each haplotype of the `-r` parent.

Since this plot considers each site independently, it is sensitive to genotyping errors and can be difficult to read across a whole genome. [pangenome paint](#pangenome-paint) and [pangenome plot paint](#pangenome-plot-paint) instead infer the inherited haplotypes along each chromosome jointly, which is more robust to these errors.
