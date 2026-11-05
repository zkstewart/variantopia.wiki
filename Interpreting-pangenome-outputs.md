# Interpreting pangenome outputs

This page describes how to interpret the haplotype blocks of the [pangenome](pangenome) mode's [paint](pangenome#pangenome-paint) sub command, and their circos plot from [plot paint](pangenome#pangenome-plot-paint). The format of each file is described on the [pangenome](pangenome) page.

## A hypothetical cross

Examples on this page are taken from a hypothetical cross between two parents, `ParentA` and `ParentB`, with 6 progeny (`Progeny1` to `Progeny6`). The genome has three chromosomes of 30, 25 and 20 Mb, with a marker every 500 bp on average.

The data were simulated with known crossovers, so that what `pangenome paint` infers can be compared to the truth. Several problems found in real data were also built in:

- **Genotyping errors.** 2% of progeny genotypes are wrong, and 10% are missing.
- **A region without markers.** The first 3 Mb of chr1 has no variant sites, as might occur if it were poorly assembled or filtered out.
- **A phase switch error.** `ParentA`'s assembled haplotypes swap at 12.5 Mb of chr2.
- **Identical haplotypes.** `ParentB`'s two haplotypes are identical from 6 to 12 Mb of chr3, as in a run of homozygosity.

`pangenome paint` recovered all 25 simulated crossovers. Its circos plot is shown in the [Circos plot](#circos-plot-pangenome-plot-paint) section below.

## Haplotype blocks (`pangenome paint`)

Each parent carries two haplotypes of every chromosome. During meiosis, these two haplotypes cross over, and each progeny inherits a single recombined haplotype from each parent. The TSV of `pangenome paint` describes each of these inherited haplotypes as a series of blocks, with each block deriving from one of the parent's two haplotypes.

### Crossovers

A crossover is where consecutive blocks of the same sample, chromosome and parent switch from one haplotype to the other. Hence, the number of crossovers in one meiosis is one fewer than the number of blocks for that sample, chromosome and parent.

When interpreting crossovers, keep in mind the following:
- Most organisms have at least one crossover per pair of chromosomes in each meiosis (the obligate crossover), and each crossover is passed on to half of the gametes. Hence, most inherited haplotypes should show zero, one or two crossovers per chromosome, with more being rare (but not *impossible*).
  - In the hypothetical cross mentioned above, the 36 inherited chromosomes (6 progeny × 3 chromosomes × 2 parents) had:

    | Num. crossovers | Chromosomes with this many crossovers |
    |---|---|
    | 0 | 15 |
    | 1 | 17 |
    | 2 | 4 |

- Many samples with many crossovers on a chromosome suggests a problem, such as a misassembled region or phase switches that were not corrected (see below).
- Crossover rates can legitimately differ between the parents since recombination often differs between male and female meiosis (heterochiasmy).

### Supporting and conflicting markers

The output file produced by `variantopia.py pangenome paint` contains two columns, `supporting` and `conflicting`, which count the markers within a block that agree or disagree with its haplotype. A conflicting marker is a progeny genotype that fits the parent's other haplotype instead, which is usually a genotyping error.

The proportion of conflicting markers (`conflicting` / (`supporting` + `conflicting`)) is a measure of a block's reliability. In the hypothetical cross, blocks had at most 1.1% conflicting markers. Real data will typically have more, since genotyping errors from short reads are not spread evenly, as they were in the simulation, but cluster in difficult regions.

- **A low proportion of conflicting markers, with many supporting markers.** The expected pattern for a reliable block.
- **A high proportion of conflicting markers.** The block may span a crossover that could not be resolved, or a region where the parental haplotypes are difficult to distinguish (see [Regions that cannot be painted](#regions-that-cannot-be-painted)).
- **Few supporting markers over a long block.** This occurs when the parent's two haplotypes are similar, so the block is weakly evidenced; this is common for blocks spanning regions of low heterozygosity.

### Phase switch corrections

`pangenome paint` relies on each parent's genotypes being phased consistently along each chromosome, such that the first allele of every genotype belongs to the same haplotype. This holds where a parent's haplotypes were assembled correctly. However, assemblers can swap between the two haplotypes partway along a chromosome, such as across a long region where the haplotypes are identical. This is a phase switch error.

Crossovers occur independently in each progeny, so we should not expect many progeny to have a crossover at the same location. A phase switch error, on the other hand, creates an apparent crossover at the same location in *every* progeny. `pangenome paint` therefore treats breakpoints shared by at least a `--phaseShared` proportion of the progeny as phase switch errors, and corrects them by swapping that parent's haplotype labels between these locations, so that each label follows one haplotype along the whole chromosome. In the hypothetical cross, the phase switch in `ParentA` was reported as:

```
# reference#0#chr2: corrected ParentA phase switch at ~12500866 (shared by 6 of 6 offspring)
```

Without this correction (`--phaseShared 0`), every progeny's haplotype from `ParentA` would gain a false crossover at 12.5 Mb of chr2.

There are a few things to keep in mind:

- **Labels follow the meiotic haplotype, not the assembly.** After a correction, a label identifies one consistent haplotype along the chromosome, so comparing progeny is valid. However, it cannot match the assembly everywhere. Of the two possible labellings, variantopia uses the one that agrees with the assembly over the most base pairs. The segments that disagree are listed as `swapped` in `<prefix>.phase_segments.tsv`; on these, a parent's haplotype `1` is the assembly's haplotype `2`, and the reference parent's labels for its reference and non-reference haplotypes are exchanged.
- **Labels are only comparable within a chromosome and parent.** Haplotype `1` on one chromosome has no connection to haplotype `1` on another.
- **Labels can change between runs.** Comparing a run with and without correction will show different colours on `swapped` segments. Adding samples or changing settings can also change which switches are detected, which can exchange the labels along a whole chromosome. This changes the names of the haplotypes only, not the crossovers or which progeny share a haplotype.
- **Corrections indicate assembly errors.** If you intend to use the parental assemblies for other purposes, the segments in `<prefix>.phase_segments.tsv` show where their haplotypes are mis-phased relative to each other.
- **Breakpoints shared by many, but not enough, progeny deserve a closer look.** A breakpoint shared by a little under the `--phaseShared` threshold may still be a phase switch, where some progeny are not counted due to a genuine crossover nearby, or due to a poorly localised breakpoint.
- **Small numbers of progeny limit detection.** At least 3 progeny must share a breakpoint for it to be corrected, so phase switches cannot be corrected with fewer than 3 progeny. With few progeny, consider setting `--phaseShared 0` and inspecting the shared breakpoints yourself.

### Regions that cannot be painted

The inherited haplotype can only be determined where a parent is heterozygous, since only there do its two haplotypes carry different alleles. Two situations limit this:

- **Regions without informative markers.** Where neither parent is heterozygous, or the sites there were filtered out, there are no markers to paint from. No block covers these regions, and they are shown in grey in the circos plot. In the hypothetical cross, this is the first 3 Mb of chr1.
- **Regions where a parent's haplotypes are identical.** In a run of homozygosity, a parent's two haplotypes are indistinguishable, so it cannot be known where within it a crossover occurred. Blocks are extended across these regions where the haplotype is the same on both sides, as this requires no crossover. Where the haplotype differs on each side, the crossover is placed somewhere within the region, which is left as a gap between blocks.

In the hypothetical cross, `Progeny3` has a crossover from `ParentB` at 9 Mb of chr3, within the region where `ParentB`'s haplotypes are identical. `pangenome paint` reports its blocks as ending at ~6 Mb and starting again at ~12 Mb, which is the most precise location the data allows. The haplotypes of other progeny from `ParentB` are the same on both sides of this region, so their blocks span it. Note that a pair of crossovers within such a region would be undetectable (and unlikely), since the haplotype is the same on either side.

This illustrates a key point of `pangenome paint`: it provides a heuristically guided approximation which is *likely* to be correct but not guaranteed. Few things in life are, and inferring haplotype inheritance from unphased variant calls is no exception.

## Circos plot (`pangenome plot paint`)

The circos plot shows the inherited haplotypes of every progeny across the genome, as concentric rings around the chromosomes. The plot of the hypothetical cross is:

![Circos plot of the hypothetical cross from pangenome plot paint](images/pangenome_plot_paint.png)

Each progeny is drawn as a pair of rings, labelled at the top of the circle. The outer ring of a pair is the haplotype inherited from the first parent (given first to `-p` of `pangenome paint`), and the inner ring is the haplotype inherited from the second parent. The legend at the centre gives the colours of each parental haplotype: by default, dark and light blue for the first parent's haplotypes `1` and `2`, and dark and light orange for the second parent's.

Things to look for:

- **A change of shade along a ring.** This is a crossover in the meiosis that produced that haplotype. Since each ring shows haplotypes from one parent, only the shade changes along a ring (e.g., from dark to light blue), never the colour. For example, `Progeny4`'s outer ring on chr1 changes shade twice, at 9 and 20 Mb.
- **Grey stretches.** These are regions without painted blocks (see [Regions that cannot be painted](#regions-that-cannot-be-painted)). Grey stretches in the same place in every ring, such as the start of chr1, indicate a region that could not be painted in any progeny, rather than a problem with particular samples. A grey stretch in a single ring, such as in `Progeny3`'s inner ring on chr3, is a crossover that could only be placed within a wide interval.
- **Changes of shade at the same position in many rings.** Since crossovers are independent between progeny, this pattern is unexpected and suggests an uncorrected phase switch or an artefact at that locus. Check the `pangenome paint` output for whether a phase switch was corrected nearby (see [Phase switch corrections](#phase-switch-corrections)). The phase switch on chr2 of the hypothetical cross was corrected, so it does not appear in the plot.
- **Long unbroken rings in many progeny for the same region.** This can indicate a region of low recombination, such as around a centromere, or a region where a parent's haplotypes are nearly identical so crossovers cannot be detected. Low numbers of supporting markers in the TSV for these blocks suggest the latter.
- **Sharing of haplotypes between progeny.** Progeny with the same shade in the same region inherited the same parental haplotype there. This can be useful for relating a trait to the parental haplotype shared by the progeny that carry it.
