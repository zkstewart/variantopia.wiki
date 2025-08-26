# Command-line usage
`variantopia.py` provides a command-line interface to a cornuc*opia * of functions capable of handling or representing variants, either from a VCF or a MSA FASTA file. To use it, you must activate different ***modes*** by providing one or more ***positional arguments*** following the initial execution of the Python script like:

`python /location/of/variantopia.py`

For example, the `plot` mode to produce plots of variant statistics over genes or chromosomes is run like:

`python /location/of/variantopia.py plot`

Other ***modes*** like `reformat` have a second level of ***positional argument*** you access like:

```
python /location/of/variantopia.py reformat geno
python /location/of/variantopia.py reformat table
python /location/of/variantopia.py reformat msa
... etc ...
```

That second level allows you to specify what format you want the VCF to be *reformat*ed into. Importantly, you should provide any *positional arguments* in their correct ***position*** or order to access the part of variantopia that you want to run.

Other ***named arguments***, like VCF input (`-i`) and plot output (`-o`) locations, are provided with an initial *-name* followed by an appropriate value.

# Details on each mode
See the following pages for details on each variantopia mode in order to run and interpret their outputs.

- [bayescan](https://github.com/zkstewart/variantopia/wiki/bayescan)
- [filter](https://github.com/zkstewart/variantopia/wiki/filter)
- [haplotype](https://github.com/zkstewart/variantopia/wiki/haplotype)
- [msa](https://github.com/zkstewart/variantopia/wiki/msa)
- [plot](https://github.com/zkstewart/variantopia/wiki/plot)
- [reformat](https://github.com/zkstewart/variantopia/wiki/reformat)
- [stats](https://github.com/zkstewart/variantopia/wiki/stats)
