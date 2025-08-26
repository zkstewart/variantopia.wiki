`variantopia.py plot` has a single mode. Receiving a VCF file with optional inputs of genome FASTA and/or GFF3 annotation, it will enable you to generate plots of different genomic features with various statistics. Each genome feature (i.e., gene or chromosome/contig) is presented as a horizontal bar emerging from the Y-axis, and each X-axis increment corresponds to the position along each feature as residues (`-w 1`) or windows (any `-w` greater than 1).

```
usage: variantopia.py plot [-h] [-v] -i VCFFILE -o OUTPUTFILENAME -s {snpnumber,mac,maf,callrate,het} -f
                           {genes,chromosomes} -w WINDOWSIZE [--ids IDSTOPLOT [IDSTOPLOT ...]]
                           [--genome GENOMEFILE] [--gff3 GFF3FILE] [--colour {viridis,Greys,GnBu,RdBu}]
                           [--width WIDTH] [--height HEIGHT]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
  -i VCFFILE            Location of VCF file to plot
  -o OUTPUTFILENAME     Location to write plot output; file extension must be one of .png, .pdf, or .svg
  -s {snpnumber,mac,maf,callrate,het}
                        Specify which statistic to plot
  -f {genes,chromosomes}
                        Specify which type of feature to plot
  -w WINDOWSIZE         Specify the window size for statistics summarisation; a size of 1 will plot the
                        statistic for each nucleotide position individually, while larger sizes will summarise
                        the statistic over that many basepairs in length.
  --ids IDSTOPLOT [IDSTOPLOT ...]
                        Optionally, specify the IDs of genes or chromosomes to limit plotting to;
                        alternatively, you may specify file name(s) which list these IDs, one per line.
  --genome GENOMEFILE   Specify genome file if '-f chromosomes' is used
  --gff3 GFF3FILE       Specify GFF3 file if '-f genes' is used, or if you want gene locations to be annotated
                        on a '-f chromosomes' plot
  --colour {viridis,Greys,GnBu,RdBu}
                        Optionally, specify the colour scheme to use for the plot; default is 'viridis'; refer
                        to https://matplotlib.org/stable/users/explain/colors/colormaps.html for examples
  --width WIDTH         Optionally, specify the output plot width (default=10)
  --height HEIGHT       Optionally, specify the output plot height (default=6)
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
