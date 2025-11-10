# msa

`variantopia.py msa` mode has two sub commands.

```
positional arguments:
  {plot,report}
    plot         Plot MSA statistics
    report       Report MSA variants
```

## msa plot
The `msa plot` mode allows you to input one or more multiple sequence alignments (MSAs) in FASTA format, and produces a plot representing different statistical features of that alignment for visual inspection.

```
usage: variantopia.py msa plot [-h] [-v] -i MSAFILES [MSAFILES ...] -o OUTPUTFILENAME -s {gc,mac,maf,gaprate}
                               [--suffix SUFFIXES [SUFFIXES ...]] [--colour {viridis,Greys,GnBu,RdBu}]
                               [--width WIDTH] [--height HEIGHT]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
  -i MSAFILES [MSAFILES ...]
                        Specify the location(s) of MSA FASTA file(s) to plot and/or directories containing MSA
                        files which end with any of the indicated --suffix values
  -o OUTPUTFILENAME     Location to write output file
  -s {gc,mac,maf,gaprate}
                        Specify which statistic to plot
  --suffix SUFFIXES [SUFFIXES ...]
                        Optionally, specify one or more suffixes to identify MSA files in any directories
                        specified with -i; default is '.fa .fasta .fna .faa .fas'
  --colour {viridis,Greys,GnBu,RdBu}
                        Optionally, specify the colour scheme to use for the plot; default is 'viridis'; refer
                        to https://matplotlib.org/stable/users/explain/colors/colormaps.html for examples
  --width WIDTH         Optionally, specify the output plot width (default=10)
  --height HEIGHT       Optionally, specify the output plot height (default=6)
```

`-i` can receive one or more inputs separated by whitespace e.g., `-i file1.fasta file2.fasta`. In addition to specifying files, you can also specify one or more directories that *contain* MSA files you wish to input.

`--suffix` interacts with directories specified with `-i` to specifically locate files that contain one or more different file suffixes. By default, any directory specified like `-i directory1` will be searched for files ending in a default list of recognised FASTA suffixes, which replicates an argument of `--suffix .fa .fasta .fna .faa .fas`

`-o` is used to indicate the location to write the plotted output to. The output file name must end in `.pdf` or `.svg` or `.png`, and must not already exist.

`-s` is used to specify the type of statistic to plot. Available options are:
- `gc` for the GC content at each position
- `mac` for the Minor Allele Count
- `maf` for the Minor Allele Frequency
- `gaprate` for the proportion at each position that are gap characters (`-`)

`--colour` is used to indicate the colour scheme of plotted values. See the URL in the help information for examples of the allowed schemes.

`--width` and `--height` control the output dimensions of the plot. You may want to experiment with different values to obtain a suitable display of the data.

## msa report
The `msa report` mode allows you to input one or more multiple sequence alignments (MSAs) in FASTA format, and produces a report in tab-separated values (TSV) format of the location of variants.

```
usage: variantopia.py msa report [-h] [-v] -i MSAFILES [MSAFILES ...] -f {per_variant,per_sequence} -o
                                 OUTPUTFILENAME [--suffix SUFFIXES [SUFFIXES ...]] [--reportUntilStop]

options:
  -h, --help            show this help message and exit
  -v, --version         show program's version number and exit
  -i MSAFILES [MSAFILES ...]
                        Specify the location(s) of MSA FASTA file(s) to plot and/or directories containing MSA
                        files which end with any of the indicated --suffix values
  -f {per_variant,per_sequence}
                        Specify the format of the output report file(s)
  -o OUTPUTFILENAME     Location to write output file
  --suffix SUFFIXES [SUFFIXES ...]
                        Optionally, specify one or more suffixes to identify MSA files in any directories
                        specified with -i; default is '.fa .fasta .fna .faa .fas'
  --reportUntilStop     Optionally provide this argument if you do not want to see variants reported for a
                        sequence after a stop codon is encountered in that sequence (variants will be reported
                        in other sequences if they don't encounter that stop codon)
```

`-i` and `--suffix` operate identically to `msa plot` as described above.

`-o` is used to indicate the location to write the plotted output to. You can call this whatever you want, but the file format will always be TSV, so you probably want to call it something like `file.tsv`

`-f` allows you to choose one of two different formats for the report file, as are detailed under subheadings below.

`--reportUntilStop` tweaks the behaviour of this mode to only report variants in a sequence up until a stop codon is reached; any following sequence and variants will not be reported. This can be helpful in case of premature stop codons as found in frameshift mutations, whereby your sequence, if not truncated after this point, may just report uninformative nonsense.

### per_variant format
`-f per_variant` produces a table with format like:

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

Note how this example contains the same information as in the example shown below for `-f per_sequence`, just in a format where each variant is a separate row. Genes which lack variants will not have any rows depicted in the file.

The first `#gene` column contains the prefix of each FASTA file input.

The second `position_number` column indicates the position in the MSA where a variant was identified. As demonstrated above, multiple rows can exist for the same position when describing a multiallelic variant.

The third `consensus_residue` column indicates the most common residue (amino acid or nucleotide) at that position.

The fourth `variant_residue` column indicates the observed variant; as described for the second column, additional rows are presented for multiallelic variants.

The fifth `seqs_with_variant` column indicates the sequence identifiers wherein this `variant_residue` was observed.

### per_sequence format
`-f per_sequence` produces a table with format like:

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

Note how this example contains the same information as in the example shown above for `-f per_variant`, just in a different format where each sequence is a separate row. Sequences which lack variants will not have any rows depicted in the file.

The first `#gene` column contains the prefix of each FASTA file input.

The second `sequence_id` column indicates the sequence identifier being described by this row.

The third `variants` column indicates each variant found for this sequence, in a format of `POSITION:CONSENSUS_RESIDUE:VARIANT_RESIDUE`.
