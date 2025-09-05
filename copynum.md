`variantopia.py copynum` mode has 1 sub command at this time.

```
usage: variantopia.py copynum [-h] [-v] {plot} ...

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

## copynum plot

The `copynum plot` mode allows you to use a VCF file to infer the number of haplotype/allele copy numbers there are across a genome. It does this by identifying variant sites that are informative for potential copy number inference for each sample e.g., where a sample is a homozygote where most others are heterozygotic and vice versa. Locations with full genomic deletion should occur as a value of `0` in the plot; a value of `1` can occur in short stretches due to data noise, whereas long stretches are likely to indicate hemizygous genomic deletion; and values of `2` indicate normal diploid allele presence.

This mode assumes diploidy and is unlikely it will give a reasonable output for polyploids. It will produce an interactive plotly presentation in HTML format for manual inspection of results. Sample labels in the legend can be clicked to turn them on or off. A double-click on a sample will turn off all samples except for the sample clicked on.

```
usage: variantopia.py copynum plot [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--window WINDOWSIZE]

options:
  -h, --help           show this help message and exit
  -v, --version        show program's version number and exit
  -i VCFFILE           Location of VCF file to plot copy numbers for
  -o OUTPUTFILENAME    Location to write output file; must end in .html
  --window WINDOWSIZE  Optionally specify a window size within which to obtain a median copy number value to smooth
                       the data; default==10000 but set this to 0 or 1 to turn off window smoothing
```

`--window` will help to smooth and simplify data. It can mitigate the effect of noise in your data. This value should either be `0` or `1` to turn it off, or some reasonable window size that approximates the size you'd haplotype deletion to occur as. 
