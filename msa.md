# The uniqueness statistic
Variantopia makes use of a statistic it defines as the ***uniqueness*** value. In short: this value represents the difference in the occurrence of a variant between two groups. You might think of this as being analogous to a bulk segregant analysis.

The *uniqueness* value can be calculated for each position in a MSA. A value of `0` indicates that no group of samples shows a higher proportion of samples with the variant, whereas a value of `1` indicates that a variant only occurs in one group and is not found in the other group.

As a practical example, if `10 out of 10` samples in `group 1` have a variant, and `5 out of 10` samples in `group 2` have a variant, the uniqueness value would be calculated as:

```
abs((10/10) - (5/10)) == 0.5
```

The absolute difference means it does not matter what order `group 1` and `group 2` occur as in the calculation; we just want to see what difference there is in the variant occurrence within a group. Or in other words, a measure of how *unique* the variant is in one group relative to the other.

# msa

`variantopia.py msa` mode has two sub commands.

```
positional arguments:
  {plot,report}
    plot         Plot MSA statistics
    report       Report MSA variants
```

## msa plot
The `msa plot` mode has two sub commands.

```
usage: variantopia.py msa plot [-h] [-v] {stats,alignment} ...

positional arguments:
  {stats,alignment}
    stats            Plot MSA statistics
    alignment        Visualise alignment

options:
  -h, --help         show this help message and exit
  -v, --version      show program's version number and exit
```

All further subcommands share the following arguments:

`-i` can receive one or more inputs separated by whitespace e.g., `-i file1.fasta file2.fasta`. In addition to specifying files, you can also specify one or more directories that *contain* MSA files you wish to input.

`--suffix` interacts with directories specified with `-i` to specifically locate files that contain one or more different file suffixes. By default, any directory specified like `-i directory1` will be searched for files ending in a list of recognised FASTA suffixes, which replicates an argument of `--suffix .fa .fasta .fna .faa .fas`

`--width` and `--height` control the output dimensions of the plot. You may want to experiment with different values to obtain a suitable display of the data.

`--metadata` is necessary if using the `-s uniqueness` statistic. It is expected to be a headerless, two-column, tab-separated file. Each line should be structured like:

```
+-----------------+-----+
| species_prefix1 |  0  |
+-----------------+-----+
| species_prefix2 |  1  |
+-----------------+-----+
| species_prefix3 |  2  |
+-----------------+-----+
|       ...       | ... |
+-----------------+-----+
```

The prefix values should uniquely identify sequences belonging to a particular species/sample. More than one sequence can be attributed to a single species if there are e.g., paralogs. However, each sequence in a MSA **(1) must match a prefix**, and **(2) must only match one prefix** e.g., a prefix of `sample1` would match both `sample1_gene1` and `sample10_gene1`.

A value of `0` suggests that sample should be ignored when calculating statistics (but can still appear in a visualised alignment plot). A value of `1` or `2` is used to separate two groups of samples for statistical comparison of variant ***uniqueness*** as detailed above.

### msa plot stats
The `msa plot stats` mode allows you to plot various statistics calculated from one or more MSA files. The values are presented using a colour scale (showing low to high values) to allow visual inspection of where certain statistical values may peak, with each gene presented as a row in the plot.

```
usage: variantopia.py msa plot stats [-h] [-v] -i MSAFILES [MSAFILES ...] -o OUTPUTFILENAME -s {gc,mac,maf,gaprate,uniqueness}
                                     [--metadata METADATAGROUPS] [--suffix SUFFIXES [SUFFIXES ...]]
                                     [--colour {viridis,Greys,GnBu,RdBu}] [--width WIDTH] [--height HEIGHT]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i MSAFILES [MSAFILES ...]
                        Specify the location(s) of MSA FASTA file(s) to plot and/or directories containing MSA files which end
                        with any of the indicated --suffix values
  -o OUTPUTFILENAME     Location to write output file
  -s {gc,mac,maf,gaprate,uniqueness}
                        Specify which statistic to plot

optional arguments:
  --metadata METADATAGROUPS
                        If you are choosing to produce '-s uniqueness' statistics, you must provide a headerless two-column tab-
                        separated file with a unique prefix (left) followed by its group number (1 or 2; or 0 to exclude sample
                        from calculation)
  --suffix SUFFIXES [SUFFIXES ...]
                        Optionally, specify one or more suffixes to identify MSA files in any directories specified with -i;
                        default is '.fa .fasta .fna .faa .fas'
  --colour {viridis,Greys,GnBu,RdBu}
                        Optionally, specify the colour scheme to use for the plot; default is 'viridis'; refer to
                        https://matplotlib.org/stable/users/explain/colors/colormaps.html for examples
  --width WIDTH         Optionally, specify the output plot width (default=10)
  --height HEIGHT       Optionally, specify the output plot height (default=6)
```

`-o` is used to indicate the location to write the plotted output to. The output file name must end in `.pdf` or `.svg` or `.png`, and must not already exist.

`-s` is used to specify the type of statistic to plot. Available options are:
- `gc` for the GC content at each position
- `mac` for the Minor Allele Count
- `maf` for the Minor Allele Frequency
- `gaprate` for the proportion at each position that are gap characters (`-`)
- `uniqueness` for the statistic as defined earlier; only this statistic requires you to specify a file to `--metadata`.

`--colour` is used to indicate the colour scheme of plotted values. See the URL in the help information for examples of the allowed schemes.

### msa plot alignment
The `msa plot alignment` mode allows you to plot a visualisation of the sequence alignment using [pyMSAviz](https://github.com/moshi4/pyMSAviz) as its underlying foundation. Variantopia uses a hacky method to override its default visualisation of identity values (which is essentially equivalent to the `maf` value) for each column to show alternate statistics if requested.

```
usage: variantopia.py msa plot alignment [-h] [-v] -i MSAFILES [MSAFILES ...] -o OUTPUTDIRECTORY -s {maf,gaprate,uniqueness}
                                         -f {png,pdf,svg} [--metadata METADATAGROUPS] [--domtblout DOMTBLOUTFILENAME]
                                         [--annotarium ANNOTARIUMDIR] [--suffix SUFFIXES [SUFFIXES ...]] [--width WIDTH]
                                         [--height HEIGHT] [--wrap WRAPLENGTH]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i MSAFILES [MSAFILES ...]
                        Specify the location(s) of MSA FASTA file(s) to plot and/or directories containing MSA files which end
                        with any of the indicated --suffix values
  -o OUTPUTDIRECTORY    Location to write output files
  -s {maf,gaprate,uniqueness}
                        Specify which statistic to plot
  -f {png,pdf,svg}      Specify what file type to produce

optional arguments:
  --metadata METADATAGROUPS
                        If you are choosing to produce '-s uniqueness' statistics, you must provide a headerless two-column tab-
                        separated file with a unique prefix (left) followed by its group number (1 or 2; or 0 to exclude sample
                        from calculation)
  --domtblout DOMTBLOUTFILENAME
                        If you want to annotate domains atop the MSA visual, specify a HMMER3 domtblout file containing
                        predictions for all sequences which might be located in any -i files.
  --annotarium ANNOTARIUMDIR
                        If you specify --domtblout, you need to additionally indicate the location of the annotarium repository
                        so variantopia can import necessary code
  --suffix SUFFIXES [SUFFIXES ...]
                        Optionally, specify one or more suffixes to identify MSA files in any directories specified with -i;
                        default is '.fa .fasta .fna .faa .fas'
  --width WIDTH         Optionally, specify the output plot width (default=10)
  --height HEIGHT       Optionally, specify the output plot height (default=6)
  --wrap WRAPLENGTH     Optionally, specify the length of residues to display as a single line before wrapping occurs onto a
                        subsequent line (default=60)
```

`-o` is used to indicate the directory to write one of more plotted outputs to. Note that each MSA file given to `-i` will be plotted as an individual output, unlike `msa plot stats` which collates them into a single plot.

`-f` is used to specify the file format to produce plots in.

`-s` is used to specify the type of statistic to plot. Available options are:
- `maf` for the Minor Allele Frequency; in practice this is left as the default pyMSAviz choice of showing the identity value.
- `gaprate` for the proportion at each position that are gap characters (`-`)
- `uniqueness` for the statistic as defined earlier; only this statistic requires you to specify a file to `--metadata`.

`--wrap` controls the width of the plot before a sequence is wrapped around onto subsequent lines vertically.

## msa report
The `msa report` mode allows you to input one or more multiple sequence alignments (MSAs) in FASTA format, and produces a report in tab-separated values (TSV) format of the location of variants.

```
usage: variantopia.py msa report [-h] [-v] {per_variant,per_sequence} ...

positional arguments:
  {per_variant,per_sequence}
    per_variant         Per-variant MSA report
    per_sequence        Per-sequence MSA report

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
```

`-i` and `--suffix` operate identically to `msa plot` as described above.

`-o` is used to indicate the location to write the plotted output to. You can call this whatever you want, but the file format will always be TSV, so you probably want to call it something like `file.tsv`

The report is produced in one of two formats, chosen by the sub command: `msa report per_variant` or `msa report per_sequence`. These take the same arguments, and their formats are detailed under subheadings below.

```
usage: variantopia.py msa report per_variant [-h] [-v] -i MSAFILES [MSAFILES ...] -o OUTPUTFILENAME
                                             [--suffix SUFFIXES [SUFFIXES ...]] [--reportUntilStop]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit

required arguments:
  -i MSAFILES [MSAFILES ...]
                        Specify the location(s) of MSA FASTA file(s) to plot and/or directories containing MSA files which end
                        with any of the indicated --suffix values
  -o OUTPUTFILENAME     Location to write output file

optional arguments:
  --suffix SUFFIXES [SUFFIXES ...]
                        Optionally, specify one or more suffixes to identify MSA files in any directories specified with -i;
                        default is '.fa .fasta .fna .faa .fas'
  --reportUntilStop     Optionally provide this argument if you do not want to see variants reported for a sequence after a stop
                        codon is encountered in that sequence (variants will be reported in other sequences if they don't
                        encounter that stop codon)
```

`--reportUntilStop` tweaks the behaviour of this mode to only report variants in a sequence up until a stop codon is reached; any following sequence and variants will not be reported. This can be helpful in case of premature stop codons as found in frameshift mutations, whereby your sequence, if not truncated after this point, may just report uninformative nonsense.

### per_variant format
`msa report per_variant` produces a table with format like:

```
+-------+-----------------+-------------------+-----------------+-------------------+
| #gene | position_number | consensus_residue | variant_residue | seqs_with_variant |
+-------+-----------------+-------------------+-----------------+-------------------+
| gene1 |      26         |        D          |        H        |     sp1, sp2      |
+-------+-----------------+-------------------+-----------------+-------------------+
| gene1 |      26         |        D          |        E        |        sp3        |
+-------+-----------------+-------------------+-----------------+-------------------+
| gene1 |      148        |        E          |        K        |     sp1, sp3      |
+-------+-----------------+-------------------+-----------------+-------------------+
| gene2 |      12         |        G          |        T        |   sp1, sp2, sp3   |
+-------+-----------------+-------------------+-----------------+-------------------+
```

Note how this example contains the same information as in the example shown below for `msa report per_sequence`, just in a format where each variant is a separate row. Genes which lack variants will not have any rows depicted in the file.

The first `#gene` column contains the prefix of each FASTA file input.

The second `position_number` column indicates the position in the MSA where a variant was identified. As demonstrated above, multiple rows can exist for the same position when describing a multiallelic variant.

The third `consensus_residue` column indicates the most common residue (amino acid or nucleotide) at that position.

The fourth `variant_residue` column indicates the observed variant; as described for the second column, additional rows are presented for multiallelic variants.

The fifth `seqs_with_variant` column indicates the sequence identifiers wherein this `variant_residue` was observed.

### per_sequence format
`msa report per_sequence` produces a table with format like:

```
+-------+-------------+-----------------+
| #gene | sequence_id |     variants    | 
+-------+-------------+-----------------+
| gene1 |     sp1     | 26:D:H, 148:E:K |
+-------+-------------+-----------------+
| gene1 |     sp2     |      26:D:H     |
+-------+-------------+-----------------+
| gene1 |     sp3     | 26:D:E, 148:E:K |
+-------+-------------+-----------------+
| gene2 |     sp1     |      12:G:T     |
+-------+-------------+-----------------+
| gene2 |     sp2     |      12:G:T     |
+-------+-------------+-----------------+
| gene2 |     sp3     |      12:G:T     |
+-------+-------------+-----------------+
```

Note how this example contains the same information as in the example shown above for `msa report per_variant`, just in a different format where each sequence is a separate row. Sequences which lack variants will not have any rows depicted in the file.

The first `#gene` column contains the prefix of each FASTA file input.

The second `sequence_id` column indicates the sequence identifier being described by this row.

The third `variants` column indicates each variant found for this sequence, in a format of `POSITION:CONSENSUS_RESIDUE:VARIANT_RESIDUE`.
