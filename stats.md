`variantopia.py stats` has a single mode. It allows you to produce a report in tab-separated values (TSV) format of various statistics for each chromosome/contig and for each sample.

```
usage: variantopia.py stats [-h] [-v] -i VCFFILE -o OUTPUTFILENAME

options:
  -h, --help         show this help message and exit
  -v, --version      show program's version number and exit
  -i VCFFILE         Location of VCF file
  -o OUTPUTFILENAME  Location to write statistics output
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
