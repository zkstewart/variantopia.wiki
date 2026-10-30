# Command-line usage
`variantopia.py` provides a command-line interface to a cornuc*opia * of functions capable of handling or representing variants, either from a VCF or a MSA FASTA file. To use it, you must activate different ***modes*** by providing one or more ***positional arguments*** following the initial execution of the Python script like:

`python /location/of/variantopia.py`

For example, the `vcf` mode to produce plots or reports of variant occurrence is run like:

`python /location/of/variantopia.py vcf`

This and other ***modes*** often have a second level of ***positional argument*** you access like:

```
python /location/of/variantopia.py vcf plot
python /location/of/variantopia.py vcf stats
python /location/of/variantopia.py vcf to
... etc ...
```

And in some cases it can go deeper like with:

```
python /location/of/variantopia.py vcf to table
python /location/of/variantopia.py vcf to msa
... etc ...
```

These additional levels allow you to navigate through the many functionalities that `variantopia` enables. Importantly, you should provide any *positional arguments* in their correct ***position*** or order to access the part of variantopia that you want to run.

Other ***named arguments***, like VCF input (`-i`) and plot output (`-o`) locations, are provided with an initial *-name* followed by an appropriate value. Optional arguments are denoted with two hyphens (`--`) which means they (1) act as a flag to change program behaviour, or (2) have a default value if unspecified.

# Details on each mode
See the following pages for details on each variantopia mode in order to run and interpret their outputs.

- [bayescan](https://github.com/zkstewart/variantopia/wiki/bayescan)
- [msa](https://github.com/zkstewart/variantopia/wiki/msa)
- [pangenome](https://github.com/zkstewart/variantopia/wiki/pangenome)
- [plink](https://github.com/zkstewart/variantopia/wiki/plink)
- [saige](https://github.com/zkstewart/variantopia/wiki/saige)
- [vcf](https://github.com/zkstewart/variantopia/wiki/vcf)

The format of some modes' outputs, and how to interpret them, are described on the [Interpreting outputs](https://github.com/zkstewart/variantopia/wiki/Interpreting-outputs) page.
