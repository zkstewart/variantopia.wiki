`variantopia.py reformat` mode has five sub commands.

```
positional arguments:
  {cf,geno,pos,table,msa}
    cf                  Convert to CF format e.g., for IQ-TREE2
    geno                Convert to geno format e.g., for ngsLD
    pos                 Convert to pos format e.g., for tree ngsLD
    table               Convert to table format e.g., for manual inspection
    msa                 Convert to MSA format of just variants e.g., for tree building
```

All sub commands utilise the following arguments:

`-i` will receive a single VCF file containing variant predictions.

`-o` is used to indicate the location to write the reformatted output. The output file must not already exist.

## reformat cf
The `reformat cf` mode allows you to convert a VCF file into a ***counts file*** (CF) format suitable for IQ-TREE2 PoMo modelling.

```
usage: variantopia.py reformat cf [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--genomeFile GENOMEFILE] [--snps]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
  -i VCFFILE            Location of VCF file to reformat
  -o OUTPUTFILENAME     Location to write reformatted file
  --genomeFile GENOMEFILE
                        Specify genome file unless --snps is used
  --snps                Optionally, produce a .cf with only SNPs present
```

`--genomeFile` will optionally receive a genome FASTA file, and is mandatory if you omit the `--snps` flag.

`--snps` is a flag which lets you specify whether you want the output CF to contain only variant sites. By default, every position in the `--genomeFile` will have its genotype written in non-variant CF style. For a genome-length file, this may be prohibitively large and take a very long time to produce the CF and to run IQ-TREE2.
- From personal experience, using `--snps` gives a better output for whole genomes.

## reformat geno
The `reformat geno` mode allows you to convert a VCF file into ***geno*** format suitable for ngsLD. Default values comply with ngsLD assumptions (i.e., don't specify the flag arguments unless you have a specific reason to).

```
usage: variantopia.py reformat geno [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--uncalled UNCALLEDCHARACTER]
                                    [--keepM] [--keepI]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
  -i VCFFILE            Location of VCF file to reformat
  -o OUTPUTFILENAME     Location to write reformatted file
  --uncalled UNCALLEDCHARACTER
                        Optionally, set the character to use for uncalled genotypes. Default is -1.
  --keepM               Optionally, keep multiallelic sites in the output file
  --keepI               Optionally, keep indels in the output file
```

`--uncalled` allows you to change the character used to denote an uncalled genotype. The default of negative one (`-1`) is what ngsLD assumes.

`--keepM` and `--keepI` allows you to prevent filtration of multiallelic and indel variants, respectively.

## reformat pos
The `reformat geno` mode allows you to convert a VCF file into ***pos*** format suitable for ngsLD. Default values comply with ngsLD assumptions (i.e., don't specify the flag arguments unless you have a specific reason to).

```
usage: variantopia.py reformat pos [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--header] [--keepM] [--keepI]

options:
  -h, --help         show this help message and exit
  -v, --version      show program's version number and exit
  -i VCFFILE         Location of VCF file to reformat
  -o OUTPUTFILENAME  Location to write reformatted file
  --header           Optionally, add a header to the output file
  --keepM            Optionally, keep multiallelic sites in the output file
  --keepI            Optionally, keep indels in the output file
```

`--header` allows you to add a column header for the file. Recommend to not do this, as the option is only provided for legacy reasons.

See the description for `reformat geno` above for `--keepM` and `--keepI`. You should run both `reformat geno` and `reformat pos` with the same flags to have compatible files for ngsLD input.

## reformat table
The `reformat table` mode allows you to convert a VCF file into ***tab-separated values*** format suitable for manual inspection in e.g., Excel.

```
usage: variantopia.py reformat table [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--sampleOrder SAMPLEORDERFILE]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
  -i VCFFILE            Location of VCF file to reformat
  -o OUTPUTFILENAME     Location to write reformatted file
  --sampleOrder SAMPLEORDERFILE
                        Optionally, specify a text file listing the order of samples (as columns) in the output
                        table; default is to use the VCF header order
```

`--sampleOrder` optionally allows you to modify the output ordering of columns.

An example of the output format is as follows:

```
+--------+-----+-----+-----+---------+---------+---------+-----+
| #CHROM | POS | REF | ALT | Sample1 | Sample2 | Sample3 | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
|  chr1  | 468 |  A  |  G  |   A/A   |   A/G   |   G/G   | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
|  chr1  | 982 |  T  | G,C |   T/G   |   T/C   |   C/C   | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
|  chr2  |  12 |  TG | TGG |  TG/TG  | TG/TGG  |  TG/TG  | ... |
+--------+-----+-----+-----+---------+---------+---------+-----+
```

## reformat msa
The `reformat msa` mode allows you to convert a VCF file into ***multiple sequence alignment*** (MSA) format suitable for neighbour-joining / maximum parsimony tree building. It will not produce something with true phylogenetic capability.

```
usage: variantopia.py reformat msa [-h] [-v] -i VCFFILE -o OUTPUTFILENAME [--ploidy PLOIDY]

options:
  -h, --help         show this help message and exit
  -v, --version      show program's version number and exit
  -i VCFFILE         Location of VCF file to reformat
  -o OUTPUTFILENAME  Location to write reformatted file
  --ploidy PLOIDY    Optionally, indicate the ploidy of the samples (default: 2)
```

`--ploidy` allows you to specify whether your genotypes have been called as diploids (`--ploidy 2`; default value if not provided) or some other ploidy level.
